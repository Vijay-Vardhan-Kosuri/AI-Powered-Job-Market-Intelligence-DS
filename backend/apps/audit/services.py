"""Centralized audit logging helper."""
from apps.audit.models import AuditLog


def get_client_ip(request):
    if not request:
        return ""
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")


def log_audit_event(
    actor,
    action: str,
    resource_type: str,
    resource_id: str = "",
    target_user=None,
    request=None,
    status_code: int = 200,
    details: dict = None,
):
    AuditLog.objects.create(
        actor=actor if (actor and getattr(actor, "is_authenticated", False)) else None,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id is not None else "",
        target_user=target_user,
        ip_address=get_client_ip(request),
        status_code=status_code,
        details_json=details or {},
    )
