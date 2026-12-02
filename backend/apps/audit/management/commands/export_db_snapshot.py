"""Export core CareerScope reference tables to JSON backup snapshots."""
import json
from pathlib import Path
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.institutions.models import Institution
from apps.jobs.models import JobRole
from apps.skills.models import Skill


class Command(BaseCommand):
    help = "Export reference taxonomy and institution records to a JSON snapshot."

    def add_arguments(self, parser):
        parser.add_argument("--output", type=str, default="snapshot_backup.json")

    def handle(self, *args, **options):
        payload = {
            "exported_at": timezone.now().isoformat(),
            "skills_count": Skill.objects.count(),
            "job_roles_count": JobRole.objects.count(),
            "institutions_count": Institution.objects.count(),
            "skills": list(Skill.objects.values("id", "name", "slug", "market_demand_score")),
            "job_roles": list(JobRole.objects.values("id", "title", "category", "demand_index")),
            "institutions": list(Institution.objects.values("id", "name", "code", "location")),
        }
        out_path = Path(options["output"])
        out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        self.stdout.write(self.style.SUCCESS(f"Snapshot exported to {out_path}"))
