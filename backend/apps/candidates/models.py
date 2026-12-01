from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.institutions.models import Institution
from apps.skills.models import Skill


class StudentProfile(models.Model):
    WORK_MODE_CHOICES = [
        ("any", "Any"),
        ("remote", "Remote"),
        ("hybrid", "Hybrid"),
        ("onsite", "On-site"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student_profile"
    )
    institution = models.ForeignKey(
        Institution, on_delete=models.SET_NULL, null=True, blank=True, related_name="students"
    )
    headline = models.CharField(max_length=200, blank=True, default="")
    bio = models.TextField(blank=True, default="")
    location = models.CharField(max_length=120, blank=True, default="")
    degree = models.CharField(max_length=120, blank=True, default="")
    field_of_study = models.CharField(max_length=120, blank=True, default="")
    graduation_year = models.PositiveSmallIntegerField(null=True, blank=True)
    cgpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    experience_years = models.FloatField(default=0.0)
    preferred_work_mode = models.CharField(
        max_length=20, choices=WORK_MODE_CHOICES, default="any"
    )
    preferred_locations_json = models.JSONField(default=list, blank=True)
    target_role_name = models.CharField(max_length=150, blank=True, default="")
    career_readiness_score = models.FloatField(default=0.0)
    profile_completion_pct = models.PositiveSmallIntegerField(default=0)
    resume_public_consent = models.BooleanField(default=False)
    recruiter_search_consent = models.BooleanField(default=False)
    placement_status = models.CharField(
        max_length=32,
        choices=[
            ("seeking", "Seeking Opportunities"),
            ("interviewing", "Interviewing"),
            ("placed", "Placed"),
        ],
        default="seeking",
    )
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "student_profiles"

    def calculate_profile_completion(self):
        fields = [
            bool(self.headline),
            bool(self.bio),
            bool(self.location),
            bool(self.degree),
            bool(self.field_of_study),
            bool(self.graduation_year),
            bool(self.target_role_name),
            self.skills.exists(),
            self.user.resumes.filter(is_active=True).exists(),
        ]
        self.profile_completion_pct = int(round((sum(fields) / len(fields)) * 100))
        return self.profile_completion_pct


class CandidateSkill(models.Model):
    SOURCE_CHOICES = [
        ("extracted", "Resume Extracted"),
        ("manual", "Manually Added"),
        ("verified", "Assessed / Verified"),
    ]
    PROFICIENCY_CHOICES = [
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    ]

    candidate = models.ForeignKey(
        StudentProfile, on_delete=models.CASCADE, related_name="skills"
    )
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="candidate_skills")
    source = models.CharField(max_length=24, choices=SOURCE_CHOICES, default="extracted")
    # Proficiency must remain null unless user-provided or assessed
    proficiency_level = models.CharField(
        max_length=24, choices=PROFICIENCY_CHOICES, null=True, blank=True
    )
    evidence_note = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "candidate_skills"
        unique_together = ("candidate", "skill")
