"""DRF serializers for Resume and ResumeAnalysis models."""
from rest_framework import serializers
from apps.resumes.models import Resume, ResumeAnalysis


class ResumeListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = ["id", "original_filename", "file_type", "file_size_bytes", "is_primary", "uploaded_at"]


class ResumeAnalysisSerializer(serializers.ModelSerializer):
    filename = serializers.CharField(source="resume.original_filename", read_only=True)

    class Meta:
        model = ResumeAnalysis
        fields = ["id", "resume", "filename", "predicted_role", "confidence_score", "total_skills_found", "analyzed_at"]
