import csv
import io
from django.db.models import Avg, Count, Sum
from django.utils import timezone
from django.utils.text import slugify
from rest_framework import status, views
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.jobs.models import Job, JobRole
from apps.market_intelligence.models import (
    JobMarketDataset,
    SkillClusterSummary,
    SkillDemandRecord,
)
from apps.permissions.drf_permissions import HasCareerScopePermission
from apps.skills.models import Skill, SkillCategory
from ml_engine.clustering.clusterer import cluster_job_market_profiles
from ml_engine.trend_analysis.analyzer import analyze_skill_trends


class PublicMarketIntelligenceView(views.APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        industry = (request.query_params.get("industry") or "").strip()
        location = (request.query_params.get("location") or "").strip()

        active_dataset = JobMarketDataset.objects.filter(status="active").first() or JobMarketDataset.objects.first()
        records_qs = SkillDemandRecord.objects.select_related("skill", "skill__category").all()
        if industry:
            records_qs = records_qs.filter(industry__iexact=industry)
        if location:
            records_qs = records_qs.filter(location__iexact=location)

        raw_records = [
            {
                "skill_name": r.skill.name,
                "category_name": r.skill.category.name,
                "industry": r.industry,
                "location": r.location,
                "period_month": r.period_month,
                "job_postings_count": r.job_postings_count,
                "avg_salary": r.avg_salary,
                "growth_rate": r.growth_rate,
            }
            for r in records_qs
        ]
        trends = analyze_skill_trends(raw_records)

        # Job openings & salary comparison by category from stored Jobs
        cat_rows = (
            Job.objects.filter(is_active=True, status="approved")
            .values("category")
            .annotate(
                openings=Count("id"),
                avg_salary_min=Avg("salary_min"),
                avg_salary_max=Avg("salary_max"),
            )
            .order_by("-openings")
        )
        jobs_by_category = [
            {
                "category": row["category"],
                "openings": row["openings"],
                "avg_salary": int(
                    round(((row["avg_salary_min"] or 0) + (row["avg_salary_max"] or 0)) / 2)
                )
                if (row["avg_salary_min"] or row["avg_salary_max"])
                else None,
            }
            for row in cat_rows
        ]

        # Experience distribution
        exp_buckets = [
            {"level": "Fresher (0-1 yrs)", "count": Job.objects.filter(is_active=True, experience_min__lte=1).count()},
            {"level": "Junior (1-3 yrs)", "count": Job.objects.filter(is_active=True, experience_min__gt=1, experience_min__lte=3).count()},
            {"level": "Mid-Level (3-6 yrs)", "count": Job.objects.filter(is_active=True, experience_min__gt=3, experience_min__lte=6).count()},
            {"level": "Senior (6+ yrs)", "count": Job.objects.filter(is_active=True, experience_min__gt=6).count()},
        ]

        clusters = [
            {
                "cluster_id": c.cluster_id,
                "cluster_label": c.cluster_label,
                "top_skills": c.top_skills_json,
                "sample_roles": c.sample_roles_json,
                "size_count": c.size_count,
                "summary_text": c.summary_text,
            }
            for c in SkillClusterSummary.objects.all()
        ]

        industries = sorted(
            list(SkillDemandRecord.objects.exclude(industry="").values_list("industry", flat=True).distinct())
        )
        locations = sorted(
            list(SkillDemandRecord.objects.exclude(location="").values_list("location", flat=True).distinct())
        )

        return Response(
            {
                "dataset_meta": {
                    "name": active_dataset.name if active_dataset else "No Dataset Loaded",
                    "source": active_dataset.source_label if active_dataset else "",
                    "period": active_dataset.period_label if active_dataset else "",
                    "is_sample_data": active_dataset.is_sample_data if active_dataset else True,
                    "record_count": len(raw_records),
                },
                "filters": {"industries": industries, "locations": locations},
                "top_skills": trends["top_skills"],
                "time_series": trends["time_series"],
                "time_series_skills": trends.get("time_series_skills", []),
                "emerging_skills": trends["emerging_skills"],
                "by_industry": trends["by_industry"],
                "by_location": trends["by_location"],
                "jobs_by_category": jobs_by_category,
                "experience_distribution": exp_buckets,
                "clusters": clusters,
            }
        )


class MarketDatasetManageView(views.APIView):
    """Market Intelligence Analyst & Super Admin dataset import, cleaning, and clustering."""
    permission_classes = [HasCareerScopePermission]
    permission_map = {
        "GET": ["market.datasets.manage", "market.analytics.view"],
        "POST": "market.datasets.manage",
    }
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request):
        datasets = JobMarketDataset.objects.all()
        return Response(
            [
                {
                    "id": d.id,
                    "name": d.name,
                    "source_label": d.source_label,
                    "period_label": d.period_label,
                    "description": d.description,
                    "record_count": d.record_count,
                    "is_sample_data": d.is_sample_data,
                    "status": d.status,
                    "imported_at": d.imported_at,
                    "cleaned_at": d.cleaned_at,
                }
                for d in datasets
            ]
        )

    def post(self, request):
        action = request.data.get("action", "import")
        if action == "run_clustering":
            n_clusters = int(request.data.get("n_clusters", 5))
            jobs = Job.objects.filter(is_active=True).prefetch_related("required_skills__skill")
            items = [
                {
                    "title": j.title,
                    "text": f"{j.category} {j.description}",
                    "skills": [rs.skill.name for rs in j.required_skills.all()],
                }
                for j in jobs
            ]
            clusters = cluster_job_market_profiles(items, n_clusters=n_clusters)
            active_ds = JobMarketDataset.objects.filter(status="active").first()
            SkillClusterSummary.objects.all().delete()
            for cl in clusters:
                SkillClusterSummary.objects.create(
                    dataset=active_ds,
                    cluster_id=cl["cluster_id"],
                    cluster_label=cl["cluster_label"],
                    top_skills_json=cl["top_skills"],
                    sample_roles_json=cl["sample_roles"],
                    size_count=cl["size_count"],
                    summary_text=cl["summary_text"],
                )
            log_audit_event(
                actor=request.user,
                action="MARKET_CLUSTERING_EXECUTED",
                resource_type="SkillClusterSummary",
                request=request,
                details={"clusters_count": len(clusters)},
            )
            return Response({"clusters": clusters})

        if action == "clean_dataset":
            ds_id = request.data.get("dataset_id")
            ds = JobMarketDataset.objects.filter(pk=ds_id).first()
            if not ds:
                return Response({"detail": "Dataset not found."}, status=404)
            # Clean records: remove zero/negative counts and strip whitespace
            SkillDemandRecord.objects.filter(dataset=ds, job_postings_count__lte=0).delete()
            ds.record_count = ds.demand_records.count()
            ds.status = "active"
            ds.cleaned_at = timezone.now()
            ds.save()
            return Response({"id": ds.id, "status": ds.status, "record_count": ds.record_count})

        # CSV import
        csv_file = request.FILES.get("file")
        name = (request.data.get("name") or "").strip() or "Imported Market Dataset"
        source_label = request.data.get("source_label", "Analyst CSV Upload")
        period_label = request.data.get("period_label", "2026")
        if not csv_file:
            return Response({"detail": "CSV file is required for import."}, status=400)

        decoded = csv_file.read().decode("utf-8", errors="ignore")
        reader = csv.DictReader(io.StringIO(decoded))
        ds = JobMarketDataset.objects.create(
            name=name,
            source_label=source_label,
            period_label=period_label,
            description=request.data.get("description", "Imported job-market demand CSV"),
            is_sample_data=bool(request.data.get("is_sample_data", True)),
            status="uploaded",
            uploaded_by=request.user,
        )
        default_cat, _ = SkillCategory.objects.get_or_create(
            slug="general", defaults={"name": "General"}
        )
        inserted = 0
        for row in reader:
            skill_name = (row.get("skill") or "").strip()
            if not skill_name:
                continue
            skill, _ = Skill.objects.get_or_create(
                slug=slugify(skill_name)[:140] or "skill",
                defaults={"name": skill_name, "category": default_cat},
            )
            SkillDemandRecord.objects.create(
                dataset=ds,
                skill=skill,
                job_role=(row.get("job_role") or "").strip(),
                industry=(row.get("industry") or "Technology").strip(),
                location=(row.get("location") or "Bengaluru").strip(),
                period_month=(row.get("period_month") or "2026-10").strip(),
                job_postings_count=int(float(row.get("job_postings_count") or 10)),
                avg_salary=int(float(row["avg_salary"])) if row.get("avg_salary") else None,
                growth_rate=float(row.get("growth_rate") or 5.0),
                is_sample_data=ds.is_sample_data,
            )
            inserted += 1
        ds.record_count = inserted
        ds.status = "active"
        ds.cleaned_at = timezone.now()
        ds.save()
        log_audit_event(
            actor=request.user,
            action="MARKET_DATASET_IMPORTED",
            resource_type="JobMarketDataset",
            resource_id=ds.id,
            request=request,
            status_code=201,
            details={"records": inserted},
        )
        return Response({"id": ds.id, "name": ds.name, "record_count": inserted}, status=201)
