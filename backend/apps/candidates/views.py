import io
from django.http import HttpResponse
from rest_framework import status, views
from rest_framework.response import Response
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from apps.candidates.models import CandidateSkill, StudentProfile
from apps.jobs.models import JobApplication, SavedJob
from apps.learning.models import CandidateProgress
from apps.permissions.drf_permissions import HasCareerScopePermission
from apps.recommendations.models import CareerRecommendation, SkillGapAnalysis
from apps.resumes.models import ResumeAnalysis
from apps.skills.models import Skill


class CandidateProfileView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "candidate.profile.manage"

    def _get_or_create_profile(self, user):
        profile, _ = StudentProfile.objects.get_or_create(user=user)
        return profile

    def get(self, request):
        profile = self._get_or_create_profile(request.user)
        profile.calculate_profile_completion()
        profile.save(update_fields=["profile_completion_pct"])

        skills = [
            {
                "id": cs.id,
                "skill_id": cs.skill_id,
                "name": cs.skill.name,
                "category": cs.skill.category.name,
                "source": cs.source,
                "proficiency_level": cs.proficiency_level,
                "evidence_note": cs.evidence_note,
            }
            for cs in profile.skills.select_related("skill", "skill__category").all()
        ]
        return Response(
            {
                "id": profile.id,
                "full_name": request.user.full_name,
                "email": request.user.email,
                "phone": request.user.phone,
                "initials": request.user.get_initials(),
                "institution_name": profile.institution.name if profile.institution else "",
                "headline": profile.headline,
                "bio": profile.bio,
                "location": profile.location,
                "degree": profile.degree,
                "field_of_study": profile.field_of_study,
                "graduation_year": profile.graduation_year,
                "cgpa": float(profile.cgpa) if profile.cgpa is not None else None,
                "experience_years": profile.experience_years,
                "preferred_work_mode": profile.preferred_work_mode,
                "preferred_locations": profile.preferred_locations_json,
                "target_role_name": profile.target_role_name,
                "career_readiness_score": round(profile.career_readiness_score, 1),
                "profile_completion_pct": profile.profile_completion_pct,
                "resume_public_consent": profile.resume_public_consent,
                "recruiter_search_consent": profile.recruiter_search_consent,
                "placement_status": profile.placement_status,
                "skills": skills,
            }
        )

    def patch(self, request):
        profile = self._get_or_create_profile(request.user)
        editable_fields = [
            "headline",
            "bio",
            "location",
            "degree",
            "field_of_study",
            "graduation_year",
            "cgpa",
            "experience_years",
            "preferred_work_mode",
            "target_role_name",
            "resume_public_consent",
            "recruiter_search_consent",
            "placement_status",
        ]
        for field in editable_fields:
            if field in request.data:
                setattr(profile, field, request.data[field])
        if "preferred_locations" in request.data:
            profile.preferred_locations_json = request.data["preferred_locations"]
        if "full_name" in request.data and request.data["full_name"]:
            request.user.full_name = request.data["full_name"].strip()
            request.user.save(update_fields=["full_name"])

        profile.calculate_profile_completion()
        profile.save()
        return self.get(request)


class CandidateSkillManagementView(views.APIView):
    """Add, update evidence/proficiency, or remove skills manually."""
    permission_classes = [HasCareerScopePermission]
    required_permission = "candidate.profile.manage"

    def post(self, request):
        profile, _ = StudentProfile.objects.get_or_create(user=request.user)
        skill_id = request.data.get("skill_id")
        skill_name = (request.data.get("skill_name") or "").strip()

        if skill_id:
            skill = Skill.objects.filter(pk=skill_id).first()
        elif skill_name:
            skill = Skill.objects.filter(name__iexact=skill_name).first()
        else:
            skill = None

        if not skill:
            return Response({"detail": "Valid skill_id or skill_name is required."}, status=400)

        proficiency = request.data.get("proficiency_level") or None
        evidence_note = (request.data.get("evidence_note") or "").strip()
        # Only store proficiency if user provided an assessment/evidence note or explicit level
        if proficiency and proficiency not in ("beginner", "intermediate", "advanced"):
            return Response({"detail": "Invalid proficiency_level."}, status=400)

        cs, created = CandidateSkill.objects.update_or_create(
            candidate=profile,
            skill=skill,
            defaults={
                "source": "manual" if not evidence_note else "verified",
                "proficiency_level": proficiency,
                "evidence_note": evidence_note,
            },
        )
        profile.calculate_profile_completion()
        profile.save(update_fields=["profile_completion_pct"])
        return Response(
            {
                "id": cs.id,
                "skill_id": skill.id,
                "name": skill.name,
                "category": skill.category.name,
                "source": cs.source,
                "proficiency_level": cs.proficiency_level,
                "evidence_note": cs.evidence_note,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    def delete(self, request, pk):
        profile = StudentProfile.objects.filter(user=request.user).first()
        if not profile:
            return Response({"detail": "Profile not found."}, status=404)
        deleted, _ = CandidateSkill.objects.filter(pk=pk, candidate=profile).delete()
        if not deleted:
            return Response({"detail": "Skill entry not found."}, status=404)
        profile.calculate_profile_completion()
        profile.save(update_fields=["profile_completion_pct"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class CandidateDashboardSummaryView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "recommendations.view"

    def get(self, request):
        profile, _ = StudentProfile.objects.get_or_create(user=request.user)
        profile.calculate_profile_completion()

        latest_analysis = ResumeAnalysis.objects.filter(candidate=request.user).first()
        role_recs = CareerRecommendation.objects.filter(
            candidate=request.user, job_role__isnull=False
        ).select_related("job_role")[:5]
        avg_compat = (
            round(sum(r.compatibility_score for r in role_recs) / len(role_recs), 1)
            if role_recs
            else 0.0
        )
        latest_gap = SkillGapAnalysis.objects.filter(candidate=request.user).first()
        missing_skills = latest_gap.missing_required_skills_json if latest_gap else []
        total_skills = profile.skills.count()
        saved_count = SavedJob.objects.filter(candidate=profile).count()
        applied_count = JobApplication.objects.filter(candidate=profile).count()
        completed_learning = CandidateProgress.objects.filter(
            candidate=request.user, status="completed"
        ).count()

        # Recompute readiness score dynamically from profile + skills + learning + recommendations
        readiness = min(
            100.0,
            round(
                (profile.profile_completion_pct * 0.25)
                + (min(total_skills, 15) / 15.0 * 30.0)
                + (avg_compat * 0.30)
                + (min(completed_learning, 5) / 5.0 * 15.0),
                1,
            ),
        )
        profile.career_readiness_score = readiness
        profile.save(update_fields=["profile_completion_pct", "career_readiness_score"])

        return Response(
            {
                "profile_completion_pct": profile.profile_completion_pct,
                "resume_analysis_status": "Analyzed" if latest_analysis else "Not Uploaded",
                "predicted_role": latest_analysis.predicted_role if latest_analysis else None,
                "total_extracted_skills": total_skills,
                "recommended_roles_count": role_recs.count(),
                "average_job_compatibility": avg_compat,
                "missing_skills_count": len(missing_skills),
                "missing_skills": missing_skills[:8],
                "saved_jobs_count": saved_count,
                "applied_jobs_count": applied_count,
                "career_readiness_score": readiness,
                "top_recommended_roles": [
                    {
                        "role_id": r.job_role_id,
                        "role_title": r.job_role.title,
                        "compatibility_score": r.compatibility_score,
                        "matched_skills": r.matched_skills_json,
                        "missing_required_skills": r.missing_required_skills_json,
                    }
                    for r in role_recs
                ],
            }
        )


class CandidateReportDownloadView(views.APIView):
    """Generates an actual downloadable PDF career analysis report from MySQL records."""
    permission_classes = [HasCareerScopePermission]
    required_permission = "recommendations.view"

    def get(self, request):
        profile = StudentProfile.objects.filter(user=request.user).first()
        analysis = ResumeAnalysis.objects.filter(candidate=request.user).first()
        recs = CareerRecommendation.objects.filter(
            candidate=request.user, job_role__isnull=False
        ).select_related("job_role")[:5]
        gap = SkillGapAnalysis.objects.filter(candidate=request.user).first()

        buf = io.BytesIO()
        pdf = canvas.Canvas(buf, pagesize=letter)
        y = 750
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(50, y, "CareerScope - Candidate Career Analysis Report")
        y -= 24
        pdf.setFont("Helvetica", 11)
        pdf.drawString(50, y, f"Candidate: {request.user.full_name} ({request.user.email})")
        y -= 18
        if profile:
            pdf.drawString(
                50,
                y,
                f"Readiness Score: {round(profile.career_readiness_score, 1)}% | Profile Completion: {profile.profile_completion_pct}%",
            )
            y -= 18
            skills = list(profile.skills.select_related("skill").values_list("skill__name", flat=True))
            pdf.drawString(50, y, f"Verified / Extracted Skills ({len(skills)}): {', '.join(skills[:12])}")
            y -= 24

        if analysis:
            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(50, y, f"Resume Classification: {analysis.predicted_role} ({round(analysis.confidence_score * 100, 1)}% confidence)")
            y -= 22

        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(50, y, "Top Recommended Career Roles:")
        y -= 18
        pdf.setFont("Helvetica", 10)
        for rec in recs:
            pdf.drawString(
                60,
                y,
                f"- {rec.job_role.title}: {rec.compatibility_score}% compatibility (Missing: {', '.join(rec.missing_required_skills_json[:4]) or 'None'})",
            )
            y -= 16

        if gap:
            y -= 10
            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(50, y, f"Target Role Skill Gap ({gap.target_job_role.title}):")
            y -= 18
            pdf.setFont("Helvetica", 10)
            pdf.drawString(60, y, f"Missing Required: {', '.join(gap.missing_required_skills_json) or 'None'}")
            y -= 16
            pdf.drawString(60, y, f"Missing Optional: {', '.join(gap.missing_optional_skills_json) or 'None'}")
            y -= 20

        pdf.setFont("Helvetica-Oblique", 9)
        pdf.drawString(
            50,
            60,
            "Disclaimer: Compatibility scores indicate criteria alignment and do not guarantee employment.",
        )
        pdf.showPage()
        pdf.save()
        buf.seek(0)
        resp = HttpResponse(buf.getvalue(), content_type="application/pdf")
        resp["Content-Disposition"] = 'attachment; filename="CareerScope_Career_Report.pdf"'
        return resp
