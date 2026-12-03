"""Unit tests for job application state machine and search filter parsers."""
from django.test import SimpleTestCase
from apps.jobs.filters import normalize_salary_range, parse_experience_filter
from apps.jobs.workflow import get_next_application_stages, is_valid_transition


class JobWorkflowTests(SimpleTestCase):
    def test_application_transitions(self):
        self.assertTrue(is_valid_transition("applied", "shortlisted"))
        self.assertFalse(is_valid_transition("rejected", "offered"))
        self.assertIn("interview", get_next_application_stages("shortlisted"))

    def test_filter_parsers(self):
        self.assertEqual(normalize_salary_range("1200000", "600000"), (600000, 1200000))
        self.assertEqual(parse_experience_filter("3.5"), 3.5)
        self.assertIsNone(parse_experience_filter("invalid"))
