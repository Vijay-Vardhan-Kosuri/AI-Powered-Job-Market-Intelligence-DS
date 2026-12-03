"""Input validation helpers for user accounts."""
import re
from django.core.exceptions import ValidationError


def validate_strong_password(password: str):
    if not password or len(password) < 8:
        raise ValidationError("Password must be at least 8 characters long.")
    if not re.search(r"[A-Z]", password):
        raise ValidationError("Password must contain at least one uppercase letter.")
    if not re.search(r"\d", password):
        raise ValidationError("Password must contain at least one digit.")
