"""Database layer tests for QuerySets, constraints, selectors, and integrity checks."""
import io
from django.core.management import call_command
from django.db import IntegrityError
from django.test import TestCase

from apps.accounts.models import User
from apps.candidates.managers import CandidateProfileQuerySet
from apps.candidates.models import StudentProfile
from apps.jobs.managers import ActiveJobQuerySet
from apps.jobs.models import Job
from apps.learning.models import CandidateProgress
from apps.skills.models import Skill, SkillCategory
from apps.skills.selectors import build_skill_alias_index, resolve_skill_name


class DatabaseLayerTests(TestCase):
    def test_progress_check_constraint(self):
        user = User.objects.create_user(email="chk@demo.local", password="Password@123", full_name="Chk User")
        cat = SkillCategory.objects.create(name="Languages", slug="languages")
        sk = Skill.objects.create(name="Python", slug="python", category=cat)
        with self.assertRaises(IntegrityError):
            CandidateProgress.objects.create(candidate=user, skill=sk, progress_percent=150)

    def test_skill_alias_selector_and_querysets(self):
        cat = SkillCategory.objects.create(name="Analytics", slug="analytics")
        Skill.objects.create(name="Power BI", slug="power-bi", category=cat, aliases_json=["powerbi"])
        idx = build_skill_alias_index()
        resolved = resolve_skill_name("powerbi", idx)
        self.assertIsNotNone(resolved)
        self.assertEqual(resolved.name, "Power BI")

        qs = ActiveJobQuerySet(Job)
        self.assertEqual(qs.approved_active().count(), 0)
        cand_qs = CandidateProfileQuerySet(StudentProfile)
        self.assertEqual(cand_qs.recruiter_searchable().count(), 0)

    def test_check_db_integrity_command(self):
        User.objects.create_superuser(email="sa@demo.local", password="Password@123", full_name="SA")
        out = io.StringIO()
        call_command("check_db_integrity", json=True, stdout=out)
        self.assertIn('"status": "ok"', out.getvalue())
