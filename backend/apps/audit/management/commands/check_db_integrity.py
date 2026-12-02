"""Verify database invariants across RBAC, candidate profiles, and demand datasets."""
import json
from django.core.management.base import BaseCommand
from django.db.models import F
from apps.accounts.models import User
from apps.jobs.models import Job
from apps.market_intelligence.models import SkillDemandRecord


class Command(BaseCommand):
    help = "Check database invariants and report any anomalies."

    def add_arguments(self, parser):
        parser.add_argument("--json", action="store_true", help="Output report as JSON")

    def handle(self, *args, **options):
        issues = []
        active_super_admins = User.objects.filter(
            primary_role_code="super_admin", is_active=True
        ).count()
        if active_super_admins == 0:
            issues.append("CRITICAL: No active Super Admin user found.")

        invalid_salary_jobs = Job.objects.filter(
            salary_min__isnull=False, salary_max__isnull=False, salary_min__gt=F("salary_max")
        ).count()
        if invalid_salary_jobs:
            issues.append(f"WARNING: {invalid_salary_jobs} jobs have salary_min > salary_max.")

        zero_demand = SkillDemandRecord.objects.filter(job_postings_count__lte=0).count()
        if zero_demand:
            issues.append(f"WARNING: {zero_demand} demand records have non-positive counts.")

        report = {
            "status": "ok" if not issues else "issues_found",
            "active_super_admins": active_super_admins,
            "issues": issues,
        }
        if options.get("json"):
            self.stdout.write(json.dumps(report, indent=2))
            return
        if issues:
            for item in issues:
                self.stdout.write(self.style.WARNING(item))
        else:
            self.stdout.write(self.style.SUCCESS("All database integrity checks passed."))
