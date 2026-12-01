from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.skills.models import Skill


class Resume(models.Model):
    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="resumes"
    )
    file = models.FileField(upload_to="resumes/%Y/%m/", null=True, blank=True)
    original_filename = models.CharField(max_length=255)
    file_type = models.CharField(max_length=16, default="pdf")
    file_size_bytes = models.PositiveIntegerField(default=0)
    raw_text = models.TextField(blank=True, default="")
    cleaned_text = models.TextField(blank=True, default="")
    is_primary = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True, db_index=True)
    uploaded_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = "resumes"
        ordering = ["-uploaded_at"]


class ResumeAnalysis(models.Model):
    resume = models.OneToOneField(Resume, on_delete=models.CASCADE, related_name="analysis")
    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="resume_analyses"
    )
    predicted_role = models.CharField(max_length=140, blank=True, default="")
    confidence_score = models.FloatField(default=0.0)
    extracted_education_json = models.JSONField(default=list, blank=True)
    extracted_certifications_json = models.JSONField(default=list, blank=True)
    extracted_experience_json = models.JSONField(default=list, blank=True)
    extracted_projects_json = models.JSONField(default=list, blank=True)
    section_summary_json = models.JSONField(default=dict, blank=True)
    total_skills_found = models.PositiveIntegerField(default=0)
    analysis_version = models.CharField(max_length=40, default="1.0")
    analyzed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "resume_analysis"
        ordering = ["-analyzed_at"]


class ExtractedSkill(models.Model):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name="extracted_skills")
    resume_analysis = models.ForeignKey(
        ResumeAnalysis, on_delete=models.CASCADE, related_name="skills"
    )
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="extracted_occurrences")
    raw_text_match = models.CharField(max_length=120, blank=True, default="")
    category_name = models.CharField(max_length=120, blank=True, default="")
    extraction_method = models.CharField(max_length=50, default="nlp_taxonomy")
    confidence = models.FloatField(default=0.9)
    is_confirmed_by_user = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "extracted_skills"
        unique_together = ("resume", "skill")
