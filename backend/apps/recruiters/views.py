from django.db.models import Count, Q
from django.utils.text import slugify
from rest_framework import status, views
from rest_framework.response import Response

from apps.accounts.models import Notification
from apps.audit.services import log_audit_event
from apps.candidates.models import StudentProfile
from apps.jobs.models import (
    Job,
    JobApplication,
    JobPreferredSkill,
    JobRequiredSkill,
    JobRole,
)
from apps.permissions.drf_permissions import HasCareerScopePermission
from apps.permissions.services import is_super_admin
from apps.recruiters.models import CompanyProfile, RecruiterProfile
from apps.resumes.models import ResumeAnalysis
from apps.skills.models import Skill


def _get_recruiter_profile(user):
    return RecruiterProfile.objects.select_related("company").filter(user=user).first()


class RecruiterCompanyView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "jobs.manage_own"

    def get(self, request):
        rp = _get_recruiter_profile(request.user)
        if not rp:
            return Response({"detail": "Recruiter profile not configured."}, status=404)
        c = rp.company
        return Response(
            {
                "recruiter_id": rp.id,
                "job_title": rp.job_title,
                "department": rp.department,
                "is_verified": rp.is_verified,
                "company": {
                    "id": c.id,
                    "name": c.name,
                    "industry": c.industry,
                    "company_size": c.company_size,
                    "headquarters_location": c.headquarters_location,
                    "website": c.website,
                    "description": c.description,
                    "is_verified": c.is_verified,
                },
            }
        )

    def patch(self, request):
        rp = _get_recruiter_profile(request.user)
        if not rp:
            return Response({"detail": "Recruiter profile not found."}, status=404)
        c = rp.company
        for field in ("industry", "company_size", "headquarters_location", "website", "description"):
            if field in request.data:
                setattr(c, field, request.data[field])
        if request.data.get("company_name"):
            c.name = request.data["company_name"].strip()
        c.save()
        for field in ("job_title", "department"):
            if field in request.data:
                setattr(rp, field, request.data[field])
        rp.save()
        return self.get(request)


class RecruiterJobManageView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "jobs.manage_own"

    def get(self, request):
        if is_super_admin(request.user):
            jobs = Job.objects.select_related("company").prefetch_related("required_skills__skill", "preferred_skills__skill").all()
        else:
            rp = _get_recruiter_profile(request.user)
            if not rp:
                return Response([])
            jobs = (
                Job.objects.select_related("company")
                .prefetch_related("required_skills__skill", "preferred_skills__skill")
                .filter(company=rp.company)
            )
        jobs = jobs.annotate(applications_count=Count("applications"))
        return Response(
            [
                {
                    "id": j.id,
                    "title": j.title,
                    "company_name": j.company.name,
                    "category": j.category,
                    "location": j.location,
                    "work_mode": j.work_mode,
                    "employment_type": j.employment_type,
                    "experience_min": j.experience_min,
                    "experience_max": j.experience_max,
                    "salary_min": j.salary_min,
                    "salary_max": j.salary_max,
                    "status": j.status,
                    "is_active": j.is_active,
                    "applications_count": j.applications_count,
                    "required_skills": [rs.skill.name for rs in j.required_skills.all()],
                    "preferred_skills": [ps.skill.name for ps in j.preferred_skills.all()],
                    "posted_at": j.posted_at,
                }
                for j in jobs
            ]
        )

    def post(self, request):
        rp = _get_recruiter_profile(request.user)
        if not rp:
            return Response({"detail": "Recruiter profile required to post jobs."}, status=400)

        title = (request.data.get("title") or "").strip()
        description = (request.data.get("description") or "").strip()
        if not title or not description:
            return Response({"detail": "title and description are required."}, status=400)

        job_role = None
        if request.data.get("job_role_id"):
            job_role = JobRole.objects.filter(pk=request.data["job_role_id"]).first()

        job = Job.objects.create(
            title=title,
            company=rp.company,
            recruiter=rp,
            job_role=job_role,
            category=request.data.get("category") or (job_role.category if job_role else "Software Development"),
            description=description,
            requirements_text=request.data.get("requirements_text", ""),
            location=request.data.get("location", "Bengaluru"),
            work_mode=request.data.get("work_mode", "hybrid"),
            employment_type=request.data.get("employment_type", "full_time"),
            experience_min=float(request.data.get("experience_min", 0)),
            experience_max=float(request.data.get("experience_max", 3)),
            education_requirement=request.data.get("education_requirement", "Bachelor's Degree"),
            salary_min=request.data.get("salary_min") or None,
            salary_max=request.data.get("salary_max") or None,
            status="approved" if rp.company.is_verified else "pending",
            is_active=True,
        )
        self._sync_job_skills(
            job,
            request.data.get("required_skills", []),
            request.data.get("preferred_skills", []),
        )
        log_audit_event(
            actor=request.user,
            action="JOB_CREATED",
            resource_type="Job",
            resource_id=job.id,
            request=request,
            status_code=201,
        )
        return Response({"id": job.id, "title": job.title, "status": job.status}, status=201)

    def patch(self, request, pk):
        job = Job.objects.filter(pk=pk).first()
        if not job:
            return Response({"detail": "Job not found."}, status=404)
        if not is_super_admin(request.user):
            rp = _get_recruiter_profile(request.user)
            if not rp or job.company_id != rp.company_id:
                return Response({"detail": "Cannot modify another employer's job."}, status=403)

        for field in (
            "title",
            "category",
            "description",
            "requirements_text",
            "location",
            "work_mode",
            "employment_type",
            "experience_min",
            "experience_max",
            "education_requirement",
            "salary_min",
            "salary_max",
            "is_active",
        ):
            if field in request.data:
                setattr(job, field, request.data[field])
        if request.data.get("status") in ("closed", "draft", "pending"):
            job.status = request.data["status"]
        job.save()
        if "required_skills" in request.data or "preferred_skills" in request.data:
            self._sync_job_skills(
                job,
                request.data.get("required_skills"),
                request.data.get("preferred_skills"),
            )
        return Response({"id": job.id, "title": job.title, "status": job.status, "is_active": job.is_active})

    def _sync_job_skills(self, job, req_names, pref_names):
        if req_names is not None:
            JobRequiredSkill.objects.filter(job=job).delete()
            for name in req_names:
                sk = Skill.objects.filter(name__iexact=str(name).strip()).first()
                if sk:
                    JobRequiredSkill.objects.get_or_create(job=job, skill=sk)
        if pref_names is not None:
            JobPreferredSkill.objects.filter(job=job).delete()
            for name in pref_names:
                sk = Skill.objects.filter(name__iexact=str(name).strip()).first()
                if sk:
                    JobPreferredSkill.objects.get_or_create(job=job, skill=sk)


class RecruiterApplicantsView(views.APIView):
    """Employer-isolated applicant management & consent-respecting resume visibility."""
    permission_classes = [HasCareerScopePermission]
    required_permission = "applications.manage_own"

    def get(self, request):
        job_id = request.query_params.get("job_id")
        if is_super_admin(request.user):
            qs = JobApplication.objects.select_related("job", "candidate", "candidate__user", "resume")
        else:
            rp = _get_recruiter_profile(request.user)
            if not rp:
                return Response([])
            qs = JobApplication.objects.select_related(
                "job", "candidate", "candidate__user", "resume"
            ).filter(job__company=rp.company)

        if job_id:
            qs = qs.filter(job_id=job_id)

        results = []
        for app in qs:
            cand_user = app.candidate.user
            skills = list(app.candidate.skills.select_related("skill").values_list("skill__name", flat=True))
            analysis = ResumeAnalysis.objects.filter(candidate=cand_user).first()
            # Respect consent: applicant shared via applying, or explicit resume_public_consent
            can_view_resume_summary = bool(app.resume or app.candidate.resume_public_consent)
            results.append(
                {
                    "application_id": app.id,
                    "job_id": app.job_id,
                    "job_title": app.job.title,
                    "candidate_id": cand_user.id,
                    "candidate_name": cand_user.full_name,
                    "candidate_email": cand_user.email,
                    "headline": app.candidate.headline,
                    "experience_years": app.candidate.experience_years,
                    "degree": app.candidate.degree,
                    "compatibility_score": app.compatibility_score,
                    "status": app.status,
                    "cover_note": app.cover_note,
                    "recruiter_notes": app.recruiter_notes,
                    "skills": skills,
                    "resume_summary": (
                        {
                            "predicted_role": analysis.predicted_role,
                            "education": analysis.extracted_education_json,
                            "certifications": analysis.extracted_certifications_json,
                            "projects": analysis.extracted_projects_json,
                        }
                        if (can_view_resume_summary and analysis)
                        else None
                    ),
                    "applied_at": app.applied_at,
                }
            )
        return Response(results)

    def patch(self, request, application_id):
        app = JobApplication.objects.select_related("job", "candidate__user").filter(pk=application_id).first()
        if not app:
            return Response({"detail": "Application not found."}, status=404)
        if not is_super_admin(request.user):
            rp = _get_recruiter_profile(request.user)
            if not rp or app.job.company_id != rp.company_id:
                return Response({"detail": "Cannot modify applications for another employer."}, status=403)

        new_status = request.data.get("status")
        valid_statuses = {c[0] for c in JobApplication.STATUS_CHOICES}
        if new_status:
            if new_status not in valid_statuses:
                return Response({"detail": "Invalid application status."}, status=400)
            app.status = new_status
        if "recruiter_notes" in request.data:
            app.recruiter_notes = request.data["recruiter_notes"]
        app.save()

        Notification.objects.create(
            user=app.candidate.user,
            title=f"Application Update: {app.job.title}",
            message=f"Your application status is now '{app.get_status_display()}'.",
            notification_type="application",
        )
        log_audit_event(
            actor=request.user,
            action="APPLICATION_STATUS_UPDATED",
            resource_type="JobApplication",
            resource_id=app.id,
            target_user=app.candidate.user,
            request=request,
            details={"status": app.status},
        )
        return Response({"application_id": app.id, "status": app.status, "recruiter_notes": app.recruiter_notes})


class ConsentedCandidateSearchView(views.APIView):
    """Recruiters can only search candidates who granted recruiter_search_consent."""
    permission_classes = [HasCareerScopePermission]
    required_permission = "candidates.search_consented"

    def get(self, request):
        skill = (request.query_params.get("skill") or "").strip()
        qs = StudentProfile.objects.select_related("user").filter(
            recruiter_search_consent=True, user__is_active=True
        )
        if skill:
            qs = qs.filter(skills__skill__name__icontains=skill).distinct()
        return Response(
            [
                {
                    "candidate_id": sp.user_id,
                    "full_name": sp.user.full_name,
                    "initials": sp.user.get_initials(),
                    "headline": sp.headline,
                    "location": sp.location,
                    "degree": sp.degree,
                    "experience_years": sp.experience_years,
                    "target_role": sp.target_role_name,
                    "career_readiness_score": round(sp.career_readiness_score, 1),
                    "skills": list(sp.skills.select_related("skill").values_list("skill__name", flat=True)),
                    "resume_visible": sp.resume_public_consent,
                }
                for sp in qs[:50]
            ]
        )


class EmployerVerificationView(views.APIView):
    """Platform Admin & Super Admin employer verification."""
    permission_classes = [HasCareerScopePermission]
    required_permission = "employers.verify"

    def get(self, request):
        companies = CompanyProfile.objects.all()
        return Response(
            [
                {
                    "id": c.id,
                    "name": c.name,
                    "industry": c.industry,
                    "company_size": c.company_size,
                    "headquarters_location": c.headquarters_location,
                    "website": c.website,
                    "is_verified": c.is_verified,
                    "jobs_count": c.jobs.count(),
                }
                for c in companies
            ]
        )

    def patch(self, request, company_id):
        company = CompanyProfile.objects.filter(pk=company_id).first()
        if not company:
            return Response({"detail": "Company not found."}, status=404)
        company.is_verified = bool(request.data.get("is_verified", True))
        company.verified_by = request.user
        company.save()
        RecruiterProfile.objects.filter(company=company).update(is_verified=company.is_verified)
        log_audit_event(
            actor=request.user,
            action="EMPLOYER_VERIFICATION_UPDATED",
            resource_type="CompanyProfile",
            resource_id=company.id,
            request=request,
            details={"is_verified": company.is_verified},
        )
        return Response({"id": company.id, "name": company.name, "is_verified": company.is_verified})
