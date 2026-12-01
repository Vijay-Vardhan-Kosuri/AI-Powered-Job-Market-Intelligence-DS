from django.utils import timezone
from rest_framework import status, views
from rest_framework.response import Response

from apps.accounts.models import User
from apps.audit.services import log_audit_event
from apps.candidates.models import CandidateSkill, StudentProfile
from apps.institutions.models import (
    CounselingSession,
    CounselorAssignment,
    CounselorNote,
    Institution,
)
from apps.jobs.models import JobApplication
from apps.permissions.drf_permissions import HasCareerScopePermission
from apps.permissions.models import Role, UserRole
from apps.permissions.services import is_super_admin
from apps.recommendations.models import CareerRecommendation, SkillGapAnalysis
from apps.resumes.models import ResumeAnalysis


def _get_admin_institution(user):
    if is_super_admin(user):
        return None  # unrestricted
    return Institution.objects.filter(admin_user=user, is_active=True).first()


class InstitutionListCreateView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    permission_map = {
        "GET": ["institutions.manage", "institution.students.manage", "platform.analytics.view"],
        "POST": "institutions.manage",
        "PATCH": "institutions.manage",
    }

    def get(self, request):
        if is_super_admin(request.user):
            qs = Institution.objects.select_related("admin_user").all()
        else:
            qs = Institution.objects.select_related("admin_user").filter(admin_user=request.user)
        return Response(
            [
                {
                    "id": inst.id,
                    "name": inst.name,
                    "code": inst.code,
                    "domain": inst.domain,
                    "location": inst.location,
                    "website": inst.website,
                    "contact_email": inst.contact_email,
                    "admin_email": inst.admin_user.email if inst.admin_user else None,
                    "student_count": inst.students.count(),
                    "is_verified": inst.is_verified,
                    "is_active": inst.is_active,
                }
                for inst in qs
            ]
        )

    def post(self, request):
        name = (request.data.get("name") or "").strip()
        code = (request.data.get("code") or "").strip().upper()
        if not name or not code:
            return Response({"detail": "name and code are required."}, status=400)
        admin_user = None
        if request.data.get("admin_user_id"):
            admin_user = User.objects.filter(pk=request.data["admin_user_id"]).first()
        inst = Institution.objects.create(
            name=name,
            code=code,
            domain=request.data.get("domain", ""),
            location=request.data.get("location", ""),
            website=request.data.get("website", ""),
            contact_email=request.data.get("contact_email", ""),
            admin_user=admin_user,
        )
        log_audit_event(
            actor=request.user,
            action="INSTITUTION_CREATED",
            resource_type="Institution",
            resource_id=inst.id,
            request=request,
            status_code=201,
        )
        return Response({"id": inst.id, "name": inst.name, "code": inst.code}, status=201)


class InstitutionStudentsView(views.APIView):
    """Institution Admin view: strictly isolated to the admin's own institution."""
    permission_classes = [HasCareerScopePermission]
    required_permission = "institution.students.manage"

    def get(self, request):
        if is_super_admin(request.user):
            inst_id = request.query_params.get("institution_id")
            qs = StudentProfile.objects.select_related("user", "institution").all()
            if inst_id:
                qs = qs.filter(institution_id=inst_id)
        else:
            inst = _get_admin_institution(request.user)
            if not inst:
                return Response([], status=200)
            qs = StudentProfile.objects.select_related("user", "institution").filter(institution=inst)

        results = []
        for sp in qs:
            latest_rec = CareerRecommendation.objects.filter(candidate=sp.user).first()
            latest_analysis = ResumeAnalysis.objects.filter(candidate=sp.user).first()
            skills_list = list(sp.skills.select_related("skill").values_list("skill__name", flat=True))
            apps_count = JobApplication.objects.filter(candidate=sp).count()
            results.append(
                {
                    "student_profile_id": sp.id,
                    "user_id": sp.user_id,
                    "full_name": sp.user.full_name,
                    "email": sp.user.email,
                    "institution_name": sp.institution.name if sp.institution else "Unassigned",
                    "degree": sp.degree,
                    "field_of_study": sp.field_of_study,
                    "graduation_year": sp.graduation_year,
                    "target_role": sp.target_role_name,
                    "placement_status": sp.placement_status,
                    "profile_completion_pct": sp.profile_completion_pct,
                    "career_readiness_score": round(sp.career_readiness_score, 1),
                    "has_resume": bool(latest_analysis),
                    "predicted_role": latest_analysis.predicted_role if latest_analysis else None,
                    "top_recommendation": latest_rec.job_role.title if (latest_rec and latest_rec.job_role) else None,
                    "top_compatibility": latest_rec.compatibility_score if latest_rec else None,
                    "skills": skills_list,
                    "applications_count": apps_count,
                }
            )
        return Response(results)

    def post(self, request):
        """Register a new student under the Institution Admin's institution."""
        inst = None
        if is_super_admin(request.user) and request.data.get("institution_id"):
            inst = Institution.objects.filter(pk=request.data["institution_id"]).first()
        else:
            inst = _get_admin_institution(request.user)

        if not inst:
            return Response({"detail": "No institution associated with your account."}, status=400)

        email = (request.data.get("email") or "").strip().lower()
        full_name = (request.data.get("full_name") or "").strip()
        if not email or not full_name:
            return Response({"detail": "email and full_name are required."}, status=400)
        if User.objects.filter(email=email).exists():
            return Response({"detail": "User with this email already exists."}, status=400)

        user = User.objects.create_user(
            email=email,
            password=request.data.get("password") or "Student@2026",
            full_name=full_name,
            primary_role_code="candidate",
            is_active=True,
        )
        role_obj = Role.objects.filter(code="candidate").first()
        if role_obj:
            UserRole.objects.get_or_create(user=user, role=role_obj, defaults={"assigned_by": request.user})

        sp = StudentProfile.objects.create(
            user=user,
            institution=inst,
            degree=request.data.get("degree", "B.Tech"),
            field_of_study=request.data.get("field_of_study", "Computer Science"),
            graduation_year=request.data.get("graduation_year") or 2026,
            target_role_name=request.data.get("target_role", ""),
        )
        sp.calculate_profile_completion()
        sp.save(update_fields=["profile_completion_pct"])
        log_audit_event(
            actor=request.user,
            action="INSTITUTION_STUDENT_REGISTERED",
            resource_type="StudentProfile",
            resource_id=sp.id,
            target_user=user,
            request=request,
            status_code=201,
        )
        return Response({"user_id": user.id, "full_name": user.full_name, "institution": inst.name}, status=201)


class CounselorAssignedStudentsView(views.APIView):
    """Career Counselor view: strictly isolated to assigned students."""
    permission_classes = [HasCareerScopePermission]
    required_permission = "counseling.students.view"

    def get(self, request):
        if is_super_admin(request.user):
            assignments = CounselorAssignment.objects.select_related("student", "student__student_profile").filter(is_active=True)
        else:
            assignments = CounselorAssignment.objects.select_related("student", "student__student_profile").filter(
                counselor=request.user, is_active=True
            )

        items = []
        for assign in assignments:
            student = assign.student
            sp = getattr(student, "student_profile", None)
            analysis = ResumeAnalysis.objects.filter(candidate=student).first()
            gaps = SkillGapAnalysis.objects.filter(candidate=student).first()
            recs = CareerRecommendation.objects.filter(candidate=student, job_role__isnull=False)[:3]
            items.append(
                {
                    "assignment_id": assign.id,
                    "student_id": student.id,
                    "full_name": student.full_name,
                    "email": student.email,
                    "target_role": sp.target_role_name if sp else "",
                    "career_readiness_score": round(sp.career_readiness_score, 1) if sp else 0.0,
                    "predicted_role": analysis.predicted_role if analysis else None,
                    "skills_found": analysis.total_skills_found if analysis else 0,
                    "missing_skills": gaps.missing_required_skills_json if gaps else [],
                    "top_recommendations": [
                        {"role": r.job_role.title, "score": r.compatibility_score} for r in recs
                    ],
                }
            )
        return Response(items)


class CounselorNotesSessionsView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "counseling.notes.manage"

    def _is_assigned(self, counselor, student_id):
        if is_super_admin(counselor):
            return True
        return CounselorAssignment.objects.filter(
            counselor=counselor, student_id=student_id, is_active=True
        ).exists()

    def get(self, request):
        student_id = request.query_params.get("student_id")
        if student_id and not self._is_assigned(request.user, student_id):
            return Response({"detail": "Access denied to unassigned student."}, status=403)

        notes_qs = CounselorNote.objects.select_related("student", "counselor")
        sessions_qs = CounselingSession.objects.select_related("student", "counselor")
        if not is_super_admin(request.user):
            notes_qs = notes_qs.filter(counselor=request.user)
            sessions_qs = sessions_qs.filter(counselor=request.user)
        if student_id:
            notes_qs = notes_qs.filter(student_id=student_id)
            sessions_qs = sessions_qs.filter(student_id=student_id)

        return Response(
            {
                "notes": [
                    {
                        "id": n.id,
                        "student_id": n.student_id,
                        "student_name": n.student.full_name,
                        "note_type": n.note_type,
                        "title": n.title,
                        "content": n.content,
                        "recommendations": n.recommendations_json,
                        "created_at": n.created_at,
                    }
                    for n in notes_qs[:100]
                ],
                "sessions": [
                    {
                        "id": s.id,
                        "student_id": s.student_id,
                        "student_name": s.student.full_name,
                        "topic": s.topic,
                        "scheduled_at": s.scheduled_at,
                        "status": s.status,
                        "meeting_notes": s.meeting_notes,
                    }
                    for s in sessions_qs[:100]
                ],
            }
        )

    def post(self, request):
        record_type = request.data.get("record_type", "note")
        student_id = request.data.get("student_id")
        if not student_id or not self._is_assigned(request.user, student_id):
            return Response({"detail": "Access denied to unassigned student."}, status=403)

        student = User.objects.filter(pk=student_id).first()
        if not student:
            return Response({"detail": "Student not found."}, status=404)

        if record_type == "session":
            topic = (request.data.get("topic") or "").strip()
            scheduled_at = request.data.get("scheduled_at") or timezone.now()
            if not topic:
                return Response({"detail": "topic is required."}, status=400)
            session = CounselingSession.objects.create(
                counselor=request.user,
                student=student,
                topic=topic,
                scheduled_at=scheduled_at,
                meeting_notes=request.data.get("meeting_notes", ""),
            )
            return Response({"id": session.id, "topic": session.topic, "status": session.status}, status=201)

        title = (request.data.get("title") or "").strip()
        content = (request.data.get("content") or "").strip()
        if not title or not content:
            return Response({"detail": "title and content are required."}, status=400)
        note = CounselorNote.objects.create(
            counselor=request.user,
            student=student,
            note_type=request.data.get("note_type", "guidance"),
            title=title,
            content=content,
            recommendations_json=request.data.get("recommendations", []),
        )
        return Response({"id": note.id, "title": note.title}, status=201)
