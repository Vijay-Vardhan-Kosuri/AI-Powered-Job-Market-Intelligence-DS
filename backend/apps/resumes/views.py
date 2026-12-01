from pathlib import Path
from django.conf import settings
from django.db import transaction
from rest_framework import status, views
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.permissions.drf_permissions import HasCareerScopePermission
from apps.permissions.services import is_super_admin
from apps.recommendations.services import generate_recommendations_for_candidate
from apps.resumes.models import ExtractedSkill, Resume, ResumeAnalysis
from apps.resumes.services import analyze_resume_text_and_persist, process_uploaded_resume


def _serialize_analysis(analysis: ResumeAnalysis):
    skills_qs = ExtractedSkill.objects.filter(resume_analysis=analysis).select_related("skill", "skill__category")
    categorized = {}
    skills_list = []
    for es in skills_qs:
        cat = es.category_name or es.skill.category.name
        categorized.setdefault(cat, []).append(es.skill.name)
        skills_list.append(
            {
                "id": es.id,
                "skill_id": es.skill_id,
                "name": es.skill.name,
                "category": cat,
                "raw_text_match": es.raw_text_match,
                "confidence": es.confidence,
                "is_confirmed_by_user": es.is_confirmed_by_user,
            }
        )
    return {
        "resume_id": analysis.resume_id,
        "filename": analysis.resume.original_filename,
        "file_type": analysis.resume.file_type,
        "file_size_bytes": analysis.resume.file_size_bytes,
        "uploaded_at": analysis.resume.uploaded_at,
        "is_primary": analysis.resume.is_primary,
        "predicted_role": analysis.predicted_role,
        "confidence_score": round(analysis.confidence_score * 100, 1),
        "education": analysis.extracted_education_json,
        "certifications": analysis.extracted_certifications_json,
        "experience": analysis.extracted_experience_json,
        "projects": analysis.extracted_projects_json,
        "section_summary": analysis.section_summary_json,
        "total_skills_found": analysis.total_skills_found,
        "categorized_skills": categorized,
        "extracted_skills": skills_list,
        "analyzed_at": analysis.analyzed_at,
    }


class ResumeUploadAndListView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    permission_map = {
        "GET": ["resumes.upload", "resumes.view_all"],
        "POST": "resumes.upload",
    }
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    throttle_scope = "upload"

    def get(self, request):
        if is_super_admin(request.user) and request.query_params.get("all") == "1":
            analyses = ResumeAnalysis.objects.select_related("resume", "candidate").all()[:100]
        else:
            analyses = ResumeAnalysis.objects.select_related("resume").filter(
                candidate=request.user, resume__is_active=True
            )
        return Response([_serialize_analysis(a) for a in analyses])

    def post(self, request):
        uploaded_file = request.FILES.get("file")
        if uploaded_file:
            ext = Path(uploaded_file.name).suffix.lower()
            if ext not in settings.ALLOWED_RESUME_EXTENSIONS:
                return Response(
                    {"detail": "Only PDF and DOCX resume files are supported."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if uploaded_file.size > settings.MAX_RESUME_UPLOAD_BYTES:
                return Response(
                    {"detail": "Resume file exceeds maximum size limit of 5 MB."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            try:
                analysis = process_uploaded_resume(request.user, uploaded_file)
            except ValueError as exc:
                return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        elif request.data.get("raw_text"):
            raw_text = str(request.data["raw_text"]).strip()
            if len(raw_text) < 30:
                return Response(
                    {"detail": "Please provide at least 30 characters of resume text."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            Resume.objects.filter(candidate=request.user, is_primary=True).update(is_primary=False)
            resume = Resume.objects.create(
                candidate=request.user,
                original_filename=request.data.get("filename", "pasted_resume.txt"),
                file_type="txt",
                file_size_bytes=len(raw_text.encode("utf-8")),
                is_primary=True,
                is_active=True,
            )
            analysis = analyze_resume_text_and_persist(resume, raw_text)
        else:
            return Response(
                {"detail": "Provide a PDF/DOCX file upload or raw_text."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        generate_recommendations_for_candidate(request.user)
        log_audit_event(
            actor=request.user,
            action="RESUME_ANALYZED",
            resource_type="Resume",
            resource_id=analysis.resume_id,
            request=request,
            status_code=201,
            details={"predicted_role": analysis.predicted_role, "skills_found": analysis.total_skills_found},
        )
        return Response(_serialize_analysis(analysis), status=status.HTTP_201_CREATED)


class ResumeDetailView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "resumes.upload"

    @transaction.atomic
    def delete(self, request, pk):
        resume = Resume.objects.select_for_update().filter(pk=pk, candidate=request.user).first()
        if not resume:
            return Response({"detail": "Resume not found."}, status=404)

        was_primary = resume.is_primary
        resume.is_active = False
        resume.is_primary = False
        resume.save(update_fields=["is_active", "is_primary"])

        if was_primary:
            replacement = (
                Resume.objects.select_for_update()
                .filter(candidate=request.user, is_active=True)
                .order_by("-created_at", "-id")
                .first()
            )
            if replacement:
                Resume.objects.filter(candidate=request.user, is_primary=True).update(is_primary=False)
                replacement.is_primary = True
                replacement.save(update_fields=["is_primary"])

        log_audit_event(
            actor=request.user,
            action="RESUME_DELETED",
            resource_type="Resume",
            resource_id=resume.id,
            request=request,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)
