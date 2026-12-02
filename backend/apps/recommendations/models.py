from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.jobs.models import Job, JobRole


class CareerRecommendation(models.Model):
    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="career_recommendations"
    )
    job_role = models.ForeignKey(
        JobRole, on_delete=models.CASCADE, related_name="recommendations", null=True, blank=True
    )
    job = models.ForeignKey(
        Job, on_delete=models.CASCADE, related_name="recommendations", null=True, blank=True
    )
    compatibility_score = models.FloatField(default=0.0, db_index=True)
    required_skill_score = models.FloatField(default=0.0)
    preferred_skill_score = models.FloatField(default=0.0)
    text_similarity_score = models.FloatField(default=0.0)
    experience_score = models.FloatField(default=0.0)
    education_score = models.FloatField(default=0.0)
    matched_skills_json = models.JSONField(default=list, blank=True)
    missing_required_skills_json = models.JSONField(default=list, blank=True)
    missing_preferred_skills_json = models.JSONField(default=list, blank=True)
    explanation_json = models.JSONField(default=dict, blank=True)
    is_fallback = models.BooleanField(default=False)
    generated_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = "career_recommendations"
        ordering = ["-compatibility_score", "-generated_at"]
        indexes = [
            models.Index(fields=["candidate", "-compatibility_score"], name="idx_rec_cand_score"),
        ]


class SkillGapAnalysis(models.Model):
    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="skill_gap_analyses"
    )
    target_job_role = models.ForeignKey(
        JobRole, on_delete=models.CASCADE, related_name="skill_gap_analyses"
    )
    existing_skills_json = models.JSONField(default=list, blank=True)
    missing_required_skills_json = models.JSONField(default=list, blank=True)
    missing_optional_skills_json = models.JSONField(default=list, blank=True)
    high_demand_missing_json = models.JSONField(default=list, blank=True)
    readiness_percentage = models.FloatField(default=0.0)
    generated_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "skill_gap_analysis"
        ordering = ["-generated_at"]
