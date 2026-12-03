"""DRF serializers for Job and JobApplication models."""
from rest_framework import serializers
from apps.jobs.models import Job, JobApplication


class JobSummarySerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name", read_only=True)

    class Meta:
        model = Job
        fields = [
            "id", "title", "company_name", "category", "location",
            "work_mode", "employment_type", "experience_min", "experience_max",
            "salary_min", "salary_max", "status", "posted_at",
        ]


class JobApplicationSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source="job.title", read_only=True)

    class Meta:
        model = JobApplication
        fields = ["id", "job", "job_title", "status", "compatibility_score", "applied_at", "updated_at"]
