"""DRF serializers for LearningResource and CandidateProgress."""
from rest_framework import serializers
from apps.learning.models import CandidateProgress, LearningResource


class LearningResourceSerializer(serializers.ModelSerializer):
    skill_name = serializers.CharField(source="skill.name", read_only=True)

    class Meta:
        model = LearningResource
        fields = [
            "id", "skill", "skill_name", "title", "provider",
            "resource_type", "difficulty_level", "estimated_hours", "url", "project_suggestion",
        ]


class CandidateProgressSerializer(serializers.ModelSerializer):
    skill_name = serializers.CharField(source="skill.name", read_only=True)

    class Meta:
        model = CandidateProgress
        fields = ["id", "skill", "skill_name", "status", "progress_percent", "updated_at"]
