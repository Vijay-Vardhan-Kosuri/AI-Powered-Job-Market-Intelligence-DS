from django.db.models import Avg, Count
from rest_framework import views
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.accounts.models import User
from apps.candidates.models import CandidateSkill, StudentProfile
from apps.institutions.models import Institution
from apps.jobs.models import Job, JobApplication, JobRole
from apps.learning.models import CandidateProgress
from apps.market_intelligence.models import SkillDemandRecord
from apps.permissions.drf_permissions import HasCareerScopePermission
from apps.permissions.services import is_super_admin
from apps.recommendations.models import CareerRecommendation, SkillGapAnalysis
from apps.recruiters.models import CompanyProfile, RecruiterProfile
from apps.resumes.models import ResumeAnalysis
from apps.skills.models import Skill


class PublicOverviewStatsView(views.APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        active_jobs = Job.objects.filter(is_active=True, status="approved")
        top_skills = (
            SkillDemandRecord.objects.values("skill__name")
            .annotate(total=Count("id"))
            .order_by("-total")[:8]
        )
        if not top_skills:
            top_skills = Skill.objects.order_by("-market_demand_score").values("name")[:8]
            trending_skills = [s["name"] for s in top_skills]
        else:
            trending_skills = [s["skill__name"] for s in top_skills]

        popular_categories = list(
            active_jobs.values("category").annotate(count=Count("id")).order_by("-count")[:8]
        )
        recent_jobs = [
            {
                "id": j.id,
                "title": j.title,
                "company_name": j.company.name,
                "location": j.location,
                "work_mode": j.work_mode,
                "employment_type": j.employment_type,
                "salary_min": j.salary_min,
                "salary_max": j.salary_max,
                "experience_min": j.experience_min,
                "experience_max": j.experience_max,
                "category": j.category,
                "posted_at": j.posted_at,
                "required_skills": [rs.skill.name for rs in j.required_skills.all()[:4]],
            }
            for j in active_jobs.select_related("company").prefetch_related("required_skills__skill")[:6]
        ]

        return Response(
            {
                "stats": {
                    "active_jobs": active_jobs.count(),
                    "job_roles": JobRole.objects.count(),
                    "standardized_skills": Skill.objects.filter(is_active=True).count(),
                    "verified_employers": CompanyProfile.objects.filter(is_verified=True).count(),
                    "partner_institutions": Institution.objects.filter(is_active=True).count(),
                    "resumes_analyzed": ResumeAnalysis.objects.count(),
                },
                "trending_searches": [
                    "Data Analyst",
                    "Python Developer",
                    "Machine Learning",
                    "React Frontend",
                    "Cloud Engineer",
                    "Cybersecurity",
                ],
                "popular_categories": popular_categories,
                "trending_skills": trending_skills,
                "recent_jobs": recent_jobs,
            }
        )


class SuperAdminAnalyticsView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "platform.analytics.view"

    def get(self, request):
        top_rec_roles = list(
            CareerRecommendation.objects.filter(job_role__isnull=False)
            .values("job_role__title")
            .annotate(count=Count("id"), avg_score=Avg("compatibility_score"))
            .order_by("-count")[:8]
        )
        top_skills = list(
            Skill.objects.filter(is_active=True)
            .order_by("-market_demand_score")
            .values("name", "market_demand_score")[:10]
        )
        role_dist = list(
            User.objects.values("primary_role_code").annotate(count=Count("id")).order_by("-count")
        )
        app_status_dist = list(
            JobApplication.objects.values("status").annotate(count=Count("id")).order_by("-count")
        )

        return Response(
            {
                "kpis": {
                    "total_users": User.objects.count(),
                    "active_candidates": User.objects.filter(primary_role_code="candidate", is_active=True).count(),
                    "registered_recruiters": RecruiterProfile.objects.count(),
                    "registered_institutions": Institution.objects.count(),
                    "total_job_postings": Job.objects.count(),
                    "approved_jobs": Job.objects.filter(status="approved", is_active=True).count(),
                    "total_applications": JobApplication.objects.count(),
                    "resume_analyses": ResumeAnalysis.objects.count(),
                    "system_health": "Operational",
                },
                "most_recommended_roles": [
                    {
                        "role": r["job_role__title"],
                        "recommendations": r["count"],
                        "avg_compatibility": round(r["avg_score"] or 0.0, 1),
                    }
                    for r in top_rec_roles
                ],
                "most_demanded_skills": top_skills,
                "user_role_distribution": role_dist,
                "application_status_distribution": app_status_dist,
            }
        )


class InstitutionAnalyticsView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "institution.analytics.view"

    def get(self, request):
        if is_super_admin(request.user):
            inst_id = request.query_params.get("institution_id")
            qs = StudentProfile.objects.all()
            inst_name = "All Institutions"
            if inst_id:
                qs = qs.filter(institution_id=inst_id)
        else:
            inst = Institution.objects.filter(admin_user=request.user).first()
            if not inst:
                return Response({"institution_name": "Unassigned", "kpis": {}, "common_skills": [], "missing_skills": []})
            qs = StudentProfile.objects.filter(institution=inst)
            inst_name = inst.name

        user_ids = list(qs.values_list("user_id", flat=True))
        common_skills = list(
            CandidateSkill.objects.filter(candidate__in=qs)
            .values("skill__name")
            .annotate(count=Count("id"))
            .order_by("-count")[:10]
        )
        missing_counter = {}
        for gap in SkillGapAnalysis.objects.filter(candidate_id__in=user_ids):
            for sk in gap.missing_required_skills_json or []:
                missing_counter[sk] = missing_counter.get(sk, 0) + 1
        missing_dist = [
            {"skill": k, "students_missing": v}
            for k, v in sorted(missing_counter.items(), key=lambda kv: -kv[1])[:8]
        ]

        avg_readiness = qs.aggregate(avg=Avg("career_readiness_score"))["avg"] or 0.0
        placed_count = qs.filter(placement_status="placed").count()
        interviewing_count = qs.filter(placement_status="interviewing").count()

        return Response(
            {
                "institution_name": inst_name,
                "kpis": {
                    "total_students": qs.count(),
                    "completed_profiles": qs.filter(profile_completion_pct__gte=75).count(),
                    "students_with_resumes": ResumeAnalysis.objects.filter(candidate_id__in=user_ids).values("candidate_id").distinct().count(),
                    "avg_placement_readiness": round(avg_readiness, 1),
                    "total_applications": JobApplication.objects.filter(candidate__in=qs).count(),
                    "placed_students": placed_count,
                    "interviewing_students": interviewing_count,
                },
                "common_skills": [{"skill": s["skill__name"], "count": s["count"]} for s in common_skills],
                "missing_skills": missing_dist,
            }
        )


class RecruiterAnalyticsView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "recruiters.analytics.view"

    def get(self, request):
        if is_super_admin(request.user):
            jobs_qs = Job.objects.all()
            apps_qs = JobApplication.objects.all()
        else:
            rp = RecruiterProfile.objects.filter(user=request.user).first()
            if not rp:
                return Response({"kpis": {}, "jobs_performance": [], "candidate_skills": []})
            jobs_qs = Job.objects.filter(company=rp.company)
            apps_qs = JobApplication.objects.filter(job__company=rp.company)

        jobs_perf = [
            {
                "job_id": j.id,
                "title": j.title,
                "applications": j.applications.count(),
                "shortlisted": j.applications.filter(status__in=["shortlisted", "interview", "offered"]).count(),
                "rejected": j.applications.filter(status="rejected").count(),
            }
            for j in jobs_qs[:15]
        ]
        cand_ids = list(apps_qs.values_list("candidate_id", flat=True))
        cand_skills = list(
            CandidateSkill.objects.filter(candidate_id__in=cand_ids)
            .values("skill__name")
            .annotate(count=Count("id"))
            .order_by("-count")[:10]
        )
        return Response(
            {
                "kpis": {
                    "total_jobs_posted": jobs_qs.count(),
                    "active_vacancies": jobs_qs.filter(is_active=True, status="approved").count(),
                    "total_applications": apps_qs.count(),
                    "shortlisted_candidates": apps_qs.filter(status__in=["shortlisted", "interview", "offered"]).count(),
                    "rejected_applications": apps_qs.filter(status="rejected").count(),
                },
                "jobs_performance": jobs_perf,
                "candidate_skills": [{"skill": s["skill__name"], "count": s["count"]} for s in cand_skills],
            }
        )


class CandidateAnalyticsView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "recommendations.view"

    def get(self, request):
        profile = StudentProfile.objects.filter(user=request.user).first()
        progress = CandidateProgress.objects.filter(candidate=request.user)
        apps = JobApplication.objects.filter(candidate=profile) if profile else JobApplication.objects.none()
        recs = CareerRecommendation.objects.filter(
            candidate=request.user, job_role__isnull=False
        ).select_related("job_role")[:6]

        return Response(
            {
                "readiness_score": round(profile.career_readiness_score, 1) if profile else 0.0,
                "learning_summary": {
                    "not_started": progress.filter(status="not_started").count(),
                    "currently_learning": progress.filter(status="currently_learning").count(),
                    "completed": progress.filter(status="completed").count(),
                },
                "role_compatibility_chart": [
                    {"role": r.job_role.title, "score": r.compatibility_score} for r in recs
                ],
                "application_status_breakdown": list(
                    apps.values("status").annotate(count=Count("id"))
                ),
            }
        )
