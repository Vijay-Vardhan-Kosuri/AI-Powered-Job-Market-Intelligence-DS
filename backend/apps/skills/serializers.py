"""DRF serializers for SkillCategory and Skill taxonomy."""
from rest_framework import serializers
from apps.skills.models import Skill, SkillCategory


class SkillCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillCategory
        fields = ["id", "name", "slug", "description", "display_order"]


class SkillSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Skill
        fields = ["id", "name", "slug", "category", "category_name", "aliases_json", "market_demand_score", "is_active"]
