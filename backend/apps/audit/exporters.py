"""CSV export helper for administrative audit trails."""
import csv
import io
from apps.audit.models import AuditLog


def format_audit_logs_csv(limit: int = 500) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "actor_email", "action", "resource_type", "resource_id", "ip_address", "status_code", "created_at"])
    logs = AuditLog.objects.select_related("actor").all()[:limit]
    for log in logs:
        writer.writerow([
            log.id,
            log.actor.email if log.actor else "System",
            log.action,
            log.resource_type,
            log.resource_id,
            log.ip_address,
            log.status_code,
            log.created_at.isoformat(),
        ])
    return buf.getvalue()
