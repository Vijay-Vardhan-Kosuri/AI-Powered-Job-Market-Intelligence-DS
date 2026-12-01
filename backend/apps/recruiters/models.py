from django.conf import settings
from django.db import models
from django.utils import timezone


class CompanyProfile(models.Model):
    name = models.CharField(max_length=180, unique=True)
    slug = models.SlugField(max_length=200, unique=True)
    industry = models.CharField(max_length=120, blank=True, default="")
    company_size = models.CharField(max_length=60, blank=True, default="")
    headquarters_location = models.CharField(max_length=140, blank=True, default="")
    website = models.URLField(blank=True, default="")
    description = models.TextField(blank=True, default="")
    is_verified = models.BooleanField(default=False, db_index=True)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_companies",
    )
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "company_profiles"
        ordering = ["name"]

    def __str__(self):
        return self.name


class RecruiterProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recruiter_profile"
    )
    company = models.ForeignKey(
        CompanyProfile, on_delete=models.CASCADE, related_name="recruiters"
    )
    job_title = models.CharField(max_length=120, blank=True, default="Talent Acquisition Specialist")
    department = models.CharField(max_length=100, blank=True, default="Human Resources")
    is_verified = models.BooleanField(default=False)
    can_post_jobs = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "recruiter_profiles"
