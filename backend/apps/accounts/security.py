"""Login throttling and brute-force lockout inspection helpers."""
from datetime import timedelta
from django.utils import timezone
from apps.accounts.models import LoginAttempt


def get_recent_failed_attempts(email: str, window_minutes: int = 15) -> int:
    cutoff = timezone.now() - timedelta(minutes=window_minutes)
    return LoginAttempt.objects.filter(
        email__iexact=email.strip(),
        success=False,
        attempted_at__gte=cutoff,
    ).count()


def is_login_rate_exceeded(email: str, max_attempts: int = 5, window_minutes: int = 15) -> bool:
    return get_recent_failed_attempts(email, window_minutes=window_minutes) >= max_attempts
