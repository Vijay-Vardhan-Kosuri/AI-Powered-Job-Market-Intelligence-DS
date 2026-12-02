from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.candidates.models import StudentProfile
from apps.recruiters.models import CompanyProfile, RecruiterProfile
from apps.skills.models import Skill


class JobRole(models.Model):
    title = models.CharField(max_length=150, unique=True, db_index=True)
    slug = models.SlugField(max_length=170, unique=True)
    category = models.CharField(max_length=100, db_index=True)
    description = models.TextField(blank=True, default="")
    avg_salary_min = models.IntegerField(default=400000)
    avg_salary_max = models.IntegerField(default=1200000)
    experience_min = models.FloatField(default=0.0)
    experience_max = models.FloatField(default=3.0)
    demand_index = models.FloatField(default=70.0)
    cluster_label = models.CharField(max_length=120, blank=True, default="")
    typical_education = models.CharField(max_length=120, default="Bachelor's Degree")
    core_skills = models.ManyToManyField(Skill, related_name="job_roles", blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "job_roles"
        ordering = ["-demand_index", "title"]

    def __str__(self):
        return self.title


class Job(models.Model):
    WORK_MODES = [
        ("onsite", "On-site"),
        ("hybrid", "Hybrid"),
        ("remote", "Remote"),
    ]
    EMPLOYMENT_TYPES = [
        ("full_time", "Full-time"),
        ("internship", "Internship"),
        ("contract", "Contract"),
        ("part_time", "Part-time"),
    ]
    STATUS_CHOICES = [
        ("pending", "Pending Approval"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("closed", "Closed"),
        ("draft", "Draft"),
    ]

    title = models.CharField(max_length=180, db_index=True)
    company = models.ForeignKey(CompanyProfile, on_delete=models.CASCADE, related_name="jobs")
    recruiter = models.ForeignKey(
        RecruiterProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name="posted_jobs"
    )
    job_role = models.ForeignKey(
        JobRole, on_delete=models.SET_NULL, null=True, blank=True, related_name="jobs"
    )
    category = models.CharField(max_length=100, db_index=True)
    description = models.TextField()
    requirements_text = models.TextField(blank=True, default="")
    location = models.CharField(max_length=140, db_index=True)
    work_mode = models.CharField(max_length=24, choices=WORK_MODES, default="hybrid", db_index=True)
    employment_type = models.CharField(
        max_length=24, choices=EMPLOYMENT_TYPES, default="full_time", db_index=True
    )
    experience_min = models.FloatField(default=0.0)
    experience_max = models.FloatField(default=3.0)
    education_requirement = models.CharField(max_length=120, default="Bachelor's Degree")
    salary_min = models.IntegerField(null=True, blank=True)
    salary_max = models.IntegerField(null=True, blank=True)
    salary_currency = models.CharField(max_length=10, default="INR")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="approved", db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    is_sample_data = models.BooleanField(default=False)
    posted_at = models.DateTimeField(default=timezone.now, db_index=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "jobs"
        ordering = ["-posted_at"]
        indexes = [
            models.Index(fields=["status", "is_active", "-posted_at"], name="idx_jobs_status_active_dt"),
            models.Index(fields=["category", "location"], name="idx_jobs_cat_loc"),
        ]

    def __str__(self):
        return f"{self.title} at {self.company.name}"


class JobRequiredSkill(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="required_skills")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="required_in_jobs")
    weight = models.FloatField(default=1.0)

    class Meta:
        db_table = "job_required_skills"
        unique_together = ("job", "skill")


class JobPreferredSkill(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="preferred_skills")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="preferred_in_jobs")
    weight = models.FloatField(default=1.0)

    class Meta:
        db_table = "job_preferred_skills"
        unique_together = ("job", "skill")


class JobApplication(models.Model):
    STATUS_CHOICES = [
        ("applied", "Applied"),
        ("under_review", "Under Review"),
        ("shortlisted", "Shortlisted"),
        ("interview", "Interview Scheduled"),
        ("rejected", "Rejected"),
        ("offered", "Offered"),
        ("withdrawn", "Withdrawn"),
    ]

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    candidate = models.ForeignKey(
        StudentProfile, on_delete=models.CASCADE, related_name="applications"
    )
    resume = models.ForeignKey(
        "resumes.Resume", on_delete=models.SET_NULL, null=True, blank=True, related_name="applications"
    )
    cover_note = models.TextField(blank=True, default="")
    compatibility_score = models.FloatField(default=0.0)
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="applied", db_index=True)
    recruiter_notes = models.TextField(blank=True, default="")
    applied_at = models.DateTimeField(default=timezone.now, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "job_applications"
        unique_together = ("job", "candidate")
        ordering = ["-applied_at"]
        indexes = [
            models.Index(fields=["job", "status"], name="idx_jobapp_job_status"),
        ]


class SavedJob(models.Model):
    candidate = models.ForeignKey(
        StudentProfile, on_delete=models.CASCADE, related_name="saved_jobs"
    )
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="saved_by")
    saved_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "saved_jobs"
        unique_together = ("candidate", "job")
        ordering = ["-saved_at"]


class JobReport(models.Model):
    STATUS_CHOICES = [
        ("open", "Open"),
        ("reviewed", "Reviewed"),
        ("resolved", "Resolved"),
        ("dismissed", "Dismissed"),
    ]

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="reports")
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    reason = models.CharField(max_length=120)
    details = models.TextField(blank=True, default="")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="open")
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_job_reports",
    )
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "job_reports"
        ordering = ["-created_at"]
