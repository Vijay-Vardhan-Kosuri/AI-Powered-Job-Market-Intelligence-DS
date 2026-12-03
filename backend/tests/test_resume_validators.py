"""Unit tests for resume binary signature validation and readiness components."""
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase
from apps.candidates.readiness import build_readiness_tips, compute_readiness_components
from apps.resumes.validators import validate_resume_file_signature


class ResumeValidatorTests(SimpleTestCase):
    def test_magic_byte_validation(self):
        validate_resume_file_signature("cv.pdf", b"%PDF-1.4 content")
        validate_resume_file_signature("cv.docx", b"PK\x03\x04 content")
        with self.assertRaises(ValidationError):
            validate_resume_file_signature("fake.pdf", b"not-a-pdf")

    def test_readiness_components(self):
        res = compute_readiness_components(80, 10, 75.0, 2)
        self.assertGreater(res["total_readiness"], 50.0)
        tips = build_readiness_tips(50, 4, False)
        self.assertEqual(len(tips), 3)
