from django.conf import settings
from django.db import models
from django.utils import timezone


class Institution(models.Model):
    name = models.CharField(max_length=200, unique=True)
    code = models.CharField(max_length=40, unique=True, db_index=True)
    domain = models.CharField(max_length=120, blank=True, default="")
    location = models.CharField(max_length=160, blank=True, default="")
    website = models.URLField(blank=True, default="")
    contact_email = models.EmailField(blank=True, default="")
    admin_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_institutions",
    )
    is_verified = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "institutions"
        ordering = ["name"]

    def __str__(self):
        return self.name


class CounselorAssignment(models.Model):
    counselor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="counselor_student_assignments",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assigned_counselors",
    )
    institution = models.ForeignKey(
        Institution, on_delete=models.SET_NULL, null=True, blank=True, related_name="assignments"
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_counselor_assignments",
    )
    is_active = models.BooleanField(default=True)
    assigned_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "counselor_assignments"
        unique_together = ("counselor", "student")


class CounselorNote(models.Model):
    NOTE_TYPES = [
        ("guidance", "Career Guidance"),
        ("skill_plan", "Skill Plan"),
        ("resume_review", "Resume Review"),
        ("progress", "Progress Check"),
    ]

    counselor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="counselor_notes_written"
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="counselor_notes_received"
    )
    note_type = models.CharField(max_length=32, choices=NOTE_TYPES, default="guidance")
    title = models.CharField(max_length=180)
    content = models.TextField()
    recommendations_json = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "counselor_notes"
        ordering = ["-created_at"]


class CounselingSession(models.Model):
    STATUS_CHOICES = [
        ("scheduled", "Scheduled"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    counselor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="counseling_sessions"
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student_sessions"
    )
    topic = models.CharField(max_length=200)
    scheduled_at = models.DateTimeField()
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="scheduled")
    meeting_notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "counseling_sessions"
        ordering = ["-scheduled_at"]
