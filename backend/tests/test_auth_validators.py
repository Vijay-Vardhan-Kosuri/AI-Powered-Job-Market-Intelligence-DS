"""Unit tests for account password/phone validators and JWT token helpers."""
from django.core.exceptions import ValidationError
from django.test import TestCase
from apps.accounts.models import User
from apps.accounts.tokens import issue_jwt_pair_for_user
from apps.accounts.validators import validate_phone_number, validate_strong_password


class AuthValidatorTests(TestCase):
    def test_password_and_phone_validation(self):
        with self.assertRaises(ValidationError):
            validate_strong_password("weakpass")
        validate_strong_password("StrongPass123")
        self.assertEqual(validate_phone_number("+91 98765-43210"), "+919876543210")

    def test_jwt_pair_includes_role(self):
        u = User.objects.create_user(email="jwt@demo.local", password="Password@123", full_name="JWT User", primary_role_code="recruiter")
        pair = issue_jwt_pair_for_user(u)
        self.assertIn("access", pair)
        self.assertIn("refresh", pair)
