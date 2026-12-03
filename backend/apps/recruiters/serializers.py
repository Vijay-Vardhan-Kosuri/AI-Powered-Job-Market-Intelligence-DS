"""DRF serializers for CompanyProfile and RecruiterProfile."""
from rest_framework import serializers
from apps.recruiters.models import CompanyProfile, RecruiterProfile


class CompanyProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyProfile
        fields = ["id", "name", "slug", "industry", "company_size", "headquarters_location", "website", "is_verified"]


class RecruiterProfileSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name", read_only=True)

    class Meta:
        model = RecruiterProfile
        fields = ["id", "company", "company_name", "job_title", "department", "is_verified", "can_post_jobs"]
