"""DRF serializers for CareerRecommendation and SkillGapAnalysis."""
from rest_framework import serializers
from apps.recommendations.models import CareerRecommendation, SkillGapAnalysis


class CareerRecommendationSerializer(serializers.ModelSerializer):
    role_title = serializers.CharField(source="job_role.title", read_only=True)

    class Meta:
        model = CareerRecommendation
        fields = [
            "id", "job_role", "role_title", "compatibility_score",
            "required_skill_score", "preferred_skill_score", "text_similarity_score",
            "experience_score", "education_score", "matched_skills_json",
            "missing_required_skills_json", "is_fallback", "generated_at",
        ]


class SkillGapSerializer(serializers.ModelSerializer):
    target_role_title = serializers.CharField(source="target_job_role.title", read_only=True)

    class Meta:
        model = SkillGapAnalysis
        fields = [
            "id", "target_job_role", "target_role_title", "existing_skills_json",
            "missing_required_skills_json", "missing_optional_skills_json",
            "high_demand_missing_json", "readiness_percentage", "generated_at",
        ]
