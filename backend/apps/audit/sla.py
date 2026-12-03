"""Support ticket SLA and age calculation helpers."""
from django.utils import timezone


def compute_support_ticket_age_hours(ticket) -> float:
    delta = timezone.now() - ticket.created_at
    return round(delta.total_seconds() / 3600.0, 2)


def is_ticket_overdue(ticket, sla_hours: float = 48.0) -> bool:
    if ticket.status in ("resolved", "closed"):
        return False
    return compute_support_ticket_age_hours(ticket) > sla_hours
