from rest_framework import status, views
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import LoginAttempt
from apps.audit.models import AuditLog, SupportRequest
from apps.audit.services import log_audit_event
from apps.permissions.drf_permissions import HasCareerScopePermission
from apps.permissions.services import user_has_permission


class AuditLogListView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "audit.view"

    def get(self, request):
        action = request.query_params.get("action")
        qs = AuditLog.objects.select_related("actor", "target_user").all()
        if action:
            qs = qs.filter(action__icontains=action)
        data = [
            {
                "id": log.id,
                "actor_email": log.actor.email if log.actor else "System / Anonymous",
                "actor_name": log.actor.full_name if log.actor else "System",
                "action": log.action,
                "resource_type": log.resource_type,
                "resource_id": log.resource_id,
                "target_email": log.target_user.email if log.target_user else None,
                "ip_address": log.ip_address,
                "status_code": log.status_code,
                "details": log.details_json,
                "created_at": log.created_at,
            }
            for log in qs[:150]
        ]
        return Response(data)


class SecurityMonitoringView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "audit.view"

    def get(self, request):
        attempts = LoginAttempt.objects.all()[:150]
        failed_count = LoginAttempt.objects.filter(success=False).count()
        success_count = LoginAttempt.objects.filter(success=True).count()
        return Response(
            {
                "summary": {
                    "failed_attempts_total": failed_count,
                    "successful_logins_total": success_count,
                },
                "recent_attempts": [
                    {
                        "id": a.id,
                        "email": a.email,
                        "ip_address": a.ip_address,
                        "success": a.success,
                        "failure_reason": a.failure_reason,
                        "attempted_at": a.attempted_at,
                    }
                    for a in attempts
                ],
            }
        )


class SupportRequestView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if user_has_permission(request.user, "support.manage"):
            qs = SupportRequest.objects.select_related("requester").all()
        else:
            qs = SupportRequest.objects.select_related("requester").filter(requester=request.user)
        return Response(
            [
                {
                    "id": s.id,
                    "requester_email": s.requester.email,
                    "requester_name": s.requester.full_name,
                    "subject": s.subject,
                    "category": s.category,
                    "description": s.description,
                    "status": s.status,
                    "resolution_notes": s.resolution_notes,
                    "created_at": s.created_at,
                }
                for s in qs[:100]
            ]
        )

    def post(self, request):
        subject = (request.data.get("subject") or "").strip()
        description = (request.data.get("description") or "").strip()
        if not subject or not description:
            return Response({"detail": "subject and description are required."}, status=400)
        sr = SupportRequest.objects.create(
            requester=request.user,
            subject=subject,
            category=request.data.get("category", "general"),
            description=description,
        )
        return Response({"id": sr.id, "subject": sr.subject, "status": sr.status}, status=201)

    def patch(self, request, pk):
        if not user_has_permission(request.user, "support.manage"):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        sr = SupportRequest.objects.filter(pk=pk).first()
        if not sr:
            return Response({"detail": "Support request not found."}, status=404)
        if "status" in request.data:
            sr.status = request.data["status"]
        if "resolution_notes" in request.data:
            sr.resolution_notes = request.data["resolution_notes"]
        sr.assigned_to = request.user
        sr.save()
        log_audit_event(
            actor=request.user,
            action="SUPPORT_REQUEST_UPDATED",
            resource_type="SupportRequest",
            resource_id=sr.id,
            request=request,
        )
        return Response({"id": sr.id, "status": sr.status, "resolution_notes": sr.resolution_notes})
