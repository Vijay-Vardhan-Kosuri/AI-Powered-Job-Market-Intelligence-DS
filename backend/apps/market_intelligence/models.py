from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.skills.models import Skill


class JobMarketDataset(models.Model):
    STATUS_CHOICES = [
        ("uploaded", "Uploaded"),
        ("cleaned", "Cleaned & Preprocessed"),
        ("active", "Active"),
        ("archived", "Archived"),
    ]

    name = models.CharField(max_length=180)
    source_label = models.CharField(max_length=180, default="CareerScope Curated Sample Dataset")
    period_label = models.CharField(max_length=80, default="2025 Q4 - 2026 Q4")
    description = models.TextField(blank=True, default="")
    record_count = models.PositiveIntegerField(default=0)
    file_path = models.CharField(max_length=255, blank=True, default="")
    is_sample_data = models.BooleanField(default=True)
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="active")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    imported_at = models.DateTimeField(default=timezone.now)
    cleaned_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "job_market_datasets"
        ordering = ["-imported_at"]


class SkillDemandRecord(models.Model):
    dataset = models.ForeignKey(
        JobMarketDataset, on_delete=models.CASCADE, related_name="demand_records"
    )
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="demand_records")
    job_role = models.CharField(max_length=140, blank=True, default="", db_index=True)
    industry = models.CharField(max_length=120, blank=True, default="", db_index=True)
    location = models.CharField(max_length=120, blank=True, default="", db_index=True)
    period_month = models.CharField(max_length=20, db_index=True)  # e.g. "2026-01"
    job_postings_count = models.PositiveIntegerField(default=0)
    demand_percentage = models.FloatField(default=0.0)
    avg_salary = models.IntegerField(null=True, blank=True)
    experience_level = models.CharField(max_length=60, default="0-3 years")
    growth_rate = models.FloatField(default=0.0)
    is_sample_data = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "skill_demand_records"
        ordering = ["-period_month", "-job_postings_count"]
        indexes = [
            models.Index(fields=["period_month", "industry"], name="idx_demand_month_ind"),
            models.Index(fields=["skill", "period_month"], name="idx_demand_skill_month"),
        ]


class SkillClusterSummary(models.Model):
    dataset = models.ForeignKey(
        JobMarketDataset, on_delete=models.CASCADE, related_name="cluster_summaries", null=True, blank=True
    )
    cluster_id = models.PositiveSmallIntegerField()
    cluster_label = models.CharField(max_length=160)
    top_skills_json = models.JSONField(default=list, blank=True)
    sample_roles_json = models.JSONField(default=list, blank=True)
    size_count = models.PositiveIntegerField(default=0)
    summary_text = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "skill_cluster_summaries"
        ordering = ["cluster_id"]
