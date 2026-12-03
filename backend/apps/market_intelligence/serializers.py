"""DRF serializers for JobMarketDataset and SkillClusterSummary."""
from rest_framework import serializers
from apps.market_intelligence.models import JobMarketDataset, SkillClusterSummary


class JobMarketDatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobMarketDataset
        fields = ["id", "name", "source_label", "period_label", "record_count", "is_sample_data", "status", "imported_at"]


class SkillClusterSerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillClusterSummary
        fields = ["cluster_id", "cluster_label", "top_skills_json", "sample_roles_json", "size_count", "summary_text"]
