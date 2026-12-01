from django.db.models import Q
from rest_framework import status, views
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import Notification
from apps.audit.services import log_audit_event
from apps.candidates.models import StudentProfile
from apps.jobs.models import (
    Job,
    JobApplication,
    JobPreferredSkill,
    JobReport,
    JobRequiredSkill,
    JobRole,
    SavedJob,
)
from apps.permissions.drf_permissions import HasCareerScopePermission
from apps.permissions.services import is_super_admin, user_has_permission
from apps.recommendations.services import score_candidate_for_job
from apps.resumes.models import Resume


def serialize_job(job: Job, candidate_user=None, saved_ids=None, applied_ids=None):
    req_skills = [jrs.skill.name for jrs in job.required_skills.all()]
    pref_skills = [jps.skill.name for jps in job.preferred_skills.all()]

    compatibility = None
    compatibility_breakdown = None
    if candidate_user and candidate_user.is_authenticated and candidate_user.primary_role_code == "candidate":
        scored = score_candidate_for_job(candidate_user, job)
        compatibility = scored["compatibility_score"]
        compatibility_breakdown = scored

    return {
        "id": job.id,
        "title": job.title,
        "company_id": job.company_id,
        "company_name": job.company.name,
        "company_verified": job.company.is_verified,
        "category": job.category,
        "job_role_id": job.job_role_id,
        "job_role_title": job.job_role.title if job.job_role else None,
        "description": job.description,
        "requirements_text": job.requirements_text,
        "location": job.location,
        "work_mode": job.work_mode,
        "employment_type": job.employment_type,
        "experience_min": job.experience_min,
        "experience_max": job.experience_max,
        "education_requirement": job.education_requirement,
        "salary_min": job.salary_min,
        "salary_max": job.salary_max,
        "salary_currency": job.salary_currency,
        "status": job.status,
        "is_active": job.is_active,
        "is_sample_data": job.is_sample_data,
        "required_skills": req_skills,
        "preferred_skills": pref_skills,
        "posted_at": job.posted_at,
        "compatibility_score": compatibility,
        "compatibility_breakdown": compatibility_breakdown,
        "is_saved": (job.id in saved_ids) if saved_ids is not None else False,
        "is_applied": (job.id in applied_ids) if applied_ids is not None else False,
    }


class JobRoleListView(views.APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        category = request.query_params.get("category")
        search = (request.query_params.get("search") or "").strip()
        qs = JobRole.objects.prefetch_related("core_skills").all()
        if category:
            qs = qs.filter(category__iexact=category)
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(description__icontains=search))
        return Response(
            [
                {
                    "id": r.id,
                    "title": r.title,
                    "slug": r.slug,
                    "category": r.category,
                    "description": r.description,
                    "avg_salary_min": r.avg_salary_min,
                    "avg_salary_max": r.avg_salary_max,
                    "experience_min": r.experience_min,
                    "experience_max": r.experience_max,
                    "demand_index": r.demand_index,
                    "cluster_label": r.cluster_label,
                    "typical_education": r.typical_education,
                    "core_skills": [s.name for s in r.core_skills.all()],
                }
                for r in qs
            ]
        )


class PublicJobSearchView(views.APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        qs = (
            Job.objects.select_related("company", "job_role")
            .prefetch_related("required_skills__skill", "preferred_skills__skill")
            .filter(is_active=True, status="approved")
        )

        q = (request.query_params.get("q") or "").strip()
        company = (request.query_params.get("company") or "").strip()
        skill = (request.query_params.get("skill") or "").strip()
        location = (request.query_params.get("location") or "").strip()
        category = (request.query_params.get("category") or "").strip()
        work_mode = (request.query_params.get("work_mode") or "").strip()
        employment_type = (request.query_params.get("employment_type") or "").strip()
        education = (request.query_params.get("education") or "").strip()
        max_exp = request.query_params.get("experience")
        min_salary = request.query_params.get("min_salary")
        sort = request.query_params.get("sort", "date")

        if q:
            qs = qs.filter(
                Q(title__icontains=q)
                | Q(description__icontains=q)
                | Q(category__icontains=q)
                | Q(required_skills__skill__name__icontains=q)
            ).distinct()
        if company:
            qs = qs.filter(company__name__icontains=company)
        if skill:
            qs = qs.filter(
                Q(required_skills__skill__name__icontains=skill)
                | Q(preferred_skills__skill__name__icontains=skill)
            ).distinct()
        if location:
            qs = qs.filter(location__icontains=location)
        if category:
            qs = qs.filter(category__icontains=category)
        if work_mode:
            qs = qs.filter(work_mode=work_mode)
        if employment_type:
            qs = qs.filter(employment_type=employment_type)
        if education:
            qs = qs.filter(education_requirement__icontains=education)
        if max_exp not in (None, ""):
            try:
                exp_val = float(max_exp)
                qs = qs.filter(experience_min__lte=exp_val)
            except ValueError:
                pass
        if min_salary not in (None, ""):
            try:
                sal_val = int(min_salary)
                qs = qs.filter(Q(salary_max__gte=sal_val) | Q(salary_min__gte=sal_val))
            except ValueError:
                pass

        saved_ids = set()
        applied_ids = set()
        if request.user.is_authenticated and request.user.primary_role_code == "candidate":
            profile = StudentProfile.objects.filter(user=request.user).first()
            if profile:
                saved_ids = set(SavedJob.objects.filter(candidate=profile).values_list("job_id", flat=True))
                applied_ids = set(
                    JobApplication.objects.filter(candidate=profile).values_list("job_id", flat=True)
                )

        items = [
            serialize_job(j, request.user, saved_ids=saved_ids, applied_ids=applied_ids)
            for j in qs[:80]
        ]

        if sort == "relevance" and request.user.is_authenticated and request.user.primary_role_code == "candidate":
            items.sort(key=lambda x: x["compatibility_score"] or 0.0, reverse=True)

        return Response({"count": len(items), "results": items})


class JobDetailView(views.APIView):
    permission_classes = [AllowAny]

    def get(self, request, pk):
        job = (
            Job.objects.select_related("company", "job_role")
            .prefetch_related("required_skills__skill", "preferred_skills__skill")
            .filter(pk=pk)
            .first()
        )
        if not job:
            return Response({"detail": "Job not found."}, status=404)
        saved_ids = set()
        applied_ids = set()
        if request.user.is_authenticated and request.user.primary_role_code == "candidate":
            profile = StudentProfile.objects.filter(user=request.user).first()
            if profile:
                saved_ids = set(SavedJob.objects.filter(candidate=profile).values_list("job_id", flat=True))
                applied_ids = set(
                    JobApplication.objects.filter(candidate=profile).values_list("job_id", flat=True)
                )
        return Response(serialize_job(job, request.user, saved_ids=saved_ids, applied_ids=applied_ids))


class CandidateSavedJobsView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "jobs.apply"

    def get(self, request):
        profile, _ = StudentProfile.objects.get_or_create(user=request.user)
        saved = SavedJob.objects.filter(candidate=profile).select_related("job", "job__company")
        applied_ids = set(JobApplication.objects.filter(candidate=profile).values_list("job_id", flat=True))
        saved_ids = {s.job_id for s in saved}
        return Response(
            [
                serialize_job(s.job, request.user, saved_ids=saved_ids, applied_ids=applied_ids)
                for s in saved
            ]
        )

    def post(self, request, job_id):
        profile, _ = StudentProfile.objects.get_or_create(user=request.user)
        job = Job.objects.filter(pk=job_id, is_active=True).first()
        if not job:
            return Response({"detail": "Job not found."}, status=404)
        obj, created = SavedJob.objects.get_or_create(candidate=profile, job=job)
        if not created:
            obj.delete()
            return Response({"saved": False, "job_id": job.id})
        return Response({"saved": True, "job_id": job.id}, status=201)


class CandidateJobApplyView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "jobs.apply"

    def get(self, request):
        profile, _ = StudentProfile.objects.get_or_create(user=request.user)
        apps = JobApplication.objects.filter(candidate=profile).select_related("job", "job__company")
        return Response(
            [
                {
                    "id": a.id,
                    "job_id": a.job_id,
                    "job_title": a.job.title,
                    "company_name": a.job.company.name,
                    "location": a.job.location,
                    "status": a.status,
                    "compatibility_score": a.compatibility_score,
                    "cover_note": a.cover_note,
                    "recruiter_notes": a.recruiter_notes,
                    "applied_at": a.applied_at,
                    "updated_at": a.updated_at,
                }
                for a in apps
            ]
        )

    def post(self, request, job_id):
        profile, _ = StudentProfile.objects.get_or_create(user=request.user)
        job = Job.objects.filter(pk=job_id, is_active=True, status="approved").first()
        if not job:
            return Response({"detail": "Open job posting not found."}, status=404)
        if JobApplication.objects.filter(job=job, candidate=profile).exists():
            return Response({"detail": "You have already applied to this job."}, status=400)

        resume = Resume.objects.filter(candidate=request.user, is_active=True).first()
        scored = score_candidate_for_job(request.user, job)
        app = JobApplication.objects.create(
            job=job,
            candidate=profile,
            resume=resume,
            cover_note=(request.data.get("cover_note") or "").strip(),
            compatibility_score=scored["compatibility_score"],
            status="applied",
        )
        if job.recruiter and job.recruiter.user:
            Notification.objects.create(
                user=job.recruiter.user,
                title=f"New Application: {job.title}",
                message=f"{request.user.full_name} applied with {scored['compatibility_score']}% compatibility.",
                notification_type="application",
            )
        log_audit_event(
            actor=request.user,
            action="JOB_APPLIED",
            resource_type="JobApplication",
            resource_id=app.id,
            request=request,
            status_code=201,
        )
        return Response(
            {
                "id": app.id,
                "job_id": job.id,
                "status": app.status,
                "compatibility_score": app.compatibility_score,
            },
            status=status.HTTP_201_CREATED,
        )


class JobModerationView(views.APIView):
    """Platform Admin & Super Admin job approval/rejection and reported job moderation."""
    permission_classes = [HasCareerScopePermission]
    required_permission = "jobs.moderate"

    def get(self, request):
        jobs = Job.objects.select_related("company").all()[:150]
        reports = JobReport.objects.select_related("job", "reporter").all()[:100]
        return Response(
            {
                "jobs": [
                    {
                        "id": j.id,
                        "title": j.title,
                        "company_name": j.company.name,
                        "category": j.category,
                        "location": j.location,
                        "status": j.status,
                        "is_active": j.is_active,
                        "posted_at": j.posted_at,
                    }
                    for j in jobs
                ],
                "reports": [
                    {
                        "id": r.id,
                        "job_id": r.job_id,
                        "job_title": r.job.title,
                        "reporter_email": r.reporter.email,
                        "reason": r.reason,
                        "details": r.details,
                        "status": r.status,
                        "created_at": r.created_at,
                    }
                    for r in reports
                ],
            }
        )

    def patch(self, request, pk):
        job = Job.objects.filter(pk=pk).first()
        if not job:
            return Response({"detail": "Job not found."}, status=404)
        new_status = request.data.get("status")
        if new_status in ("approved", "rejected", "closed", "pending"):
            job.status = new_status
            if new_status == "rejected":
                job.is_active = False
            elif new_status == "approved":
                job.is_active = True
            job.save()
        log_audit_event(
            actor=request.user,
            action="JOB_MODERATED",
            resource_type="Job",
            resource_id=job.id,
            request=request,
            details={"status": job.status},
        )
        return Response({"id": job.id, "status": job.status, "is_active": job.is_active})


class JobReportCreateView(views.APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, job_id):
        job = Job.objects.filter(pk=job_id).first()
        if not job:
            return Response({"detail": "Job not found."}, status=404)
        reason = (request.data.get("reason") or "").strip()
        if not reason:
            return Response({"detail": "reason is required."}, status=400)
        report = JobReport.objects.create(
            job=job,
            reporter=request.user,
            reason=reason,
            details=(request.data.get("details") or "").strip(),
        )
        return Response({"id": report.id, "status": report.status}, status=201)
