from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.jobs.models import JobRole
from apps.skills.models import Skill


class LearningResource(models.Model):
    LEVEL_CHOICES = [
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    ]
    RESOURCE_TYPES = [
        ("course", "Online Course"),
        ("documentation", "Official Documentation"),
        ("project", "Hands-on Project"),
        ("book", "Book / Guide"),
        ("workshop", "Interactive Lab"),
    ]

    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="learning_resources")
    title = models.CharField(max_length=200)
    provider = models.CharField(max_length=120, default="CareerScope Curated")
    resource_type = models.CharField(max_length=32, choices=RESOURCE_TYPES, default="course")
    difficulty_level = models.CharField(max_length=24, choices=LEVEL_CHOICES, default="beginner")
    estimated_hours = models.PositiveSmallIntegerField(default=12)
    url = models.URLField(blank=True, default="")
    project_suggestion = models.TextField(blank=True, default="")
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "learning_resources"
        ordering = ["skill__name", "difficulty_level"]


class LearningPath(models.Model):
    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="learning_paths"
    )
    target_job_role = models.ForeignKey(
        JobRole, on_delete=models.SET_NULL, null=True, blank=True, related_name="learning_paths"
    )
    title = models.CharField(max_length=200)
    steps_json = models.JSONField(default=list, blank=True)
    total_estimated_hours = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "learning_paths"
        ordering = ["-updated_at"]


class CandidateProgress(models.Model):
    STATUS_CHOICES = [
        ("not_started", "Not Started"),
        ("currently_learning", "Currently Learning"),
        ("completed", "Completed"),
    ]

    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="learning_progress"
    )
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="candidate_progress")
    learning_path = models.ForeignKey(
        LearningPath, on_delete=models.SET_NULL, null=True, blank=True, related_name="progress_items"
    )
    resource = models.ForeignKey(
        LearningResource, on_delete=models.SET_NULL, null=True, blank=True
    )
    status = models.CharField(
        max_length=24, choices=STATUS_CHOICES, default="not_started", db_index=True
    )
    progress_percent = models.PositiveSmallIntegerField(default=0)
    notes = models.TextField(blank=True, default="")
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "candidate_progress"
        unique_together = ("candidate", "skill")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(progress_percent__gte=0, progress_percent__lte=100),
                name="chk_progress_pct_0_100",
            ),
        ]
