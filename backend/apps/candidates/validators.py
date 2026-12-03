"""Validation helpers for candidate academic and profile fields."""
from django.core.exceptions import ValidationError


def validate_cgpa_range(cgpa):
    if cgpa is not None and (float(cgpa) < 0.0 or float(cgpa) > 10.0):
        raise ValidationError("CGPA must be between 0.0 and 10.0.")


def validate_graduation_year(year):
    if year is not None and (int(year) < 1990 or int(year) > 2035):
        raise ValidationError("Graduation year must be between 1990 and 2035.")
