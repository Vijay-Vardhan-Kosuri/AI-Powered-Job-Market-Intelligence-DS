"""Verify database invariants across RBAC, candidate profiles, and demand datasets."""
from django.core.management.base import BaseCommand
from apps.accounts.models import User
from apps.jobs.models import Job
from apps.market_intelligence.models import SkillDemandRecord


class Command(BaseCommand):
    help = "Check database invariants and report any anomalies."

    def handle(self, *args, **options):
        issues = []
        active_super_admins = User.objects.filter(
            primary_role_code="super_admin", is_active=True
        ).count()
        if active_super_admins == 0:
            issues.append("CRITICAL: No active Super Admin user found.")

        invalid_salary_jobs = Job.objects.filter(
            salary_min__isnull=False, salary_max__isnull=False
        ).extra(where=["salary_min > salary_max"]).count()
        if invalid_salary_jobs:
            issues.append(f"WARNING: {invalid_salary_jobs} jobs have salary_min > salary_max.")

        zero_demand = SkillDemandRecord.objects.filter(job_postings_count__lte=0).count()
        if zero_demand:
            issues.append(f"WARNING: {zero_demand} demand records have non-positive counts.")

        if issues:
            for item in issues:
                self.stdout.write(self.style.WARNING(item))
        else:
            self.stdout.write(self.style.SUCCESS("All database integrity checks passed."))
