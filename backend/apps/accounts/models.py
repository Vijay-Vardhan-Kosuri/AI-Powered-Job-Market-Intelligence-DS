from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Users must have an email address")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_protected_super_admin", True)
        extra_fields.setdefault("primary_role_code", "super_admin")
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ("super_admin", "Super Admin"),
        ("platform_admin", "Platform Admin"),
        ("institution_admin", "Institution Admin / Placement Officer"),
        ("career_counselor", "Career Counselor"),
        ("recruiter", "Recruiter / Employer"),
        ("candidate", "Student / Candidate"),
        ("market_analyst", "Market Intelligence Analyst"),
    ]

    email = models.EmailField(unique=True, max_length=255, db_index=True)
    full_name = models.CharField(max_length=180)
    phone = models.CharField(max_length=32, blank=True, default="")
    primary_role_code = models.CharField(
        max_length=40, choices=ROLE_CHOICES, default="candidate", db_index=True
    )
    is_active = models.BooleanField(default=True, db_index=True)
    is_staff = models.BooleanField(default=False)
    is_protected_super_admin = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        db_table = "users"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    def get_initials(self):
        parts = [p for p in self.full_name.strip().split() if p]
        if not parts:
            return "CS"
        if len(parts) == 1:
            return parts[0][:2].upper()
        return (parts[0][0] + parts[-1][0]).upper()


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ("info", "Information"),
        ("recommendation", "Recommendation"),
        ("application", "Application"),
        ("counseling", "Counseling"),
        ("security", "Security"),
        ("system", "System"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=32, choices=NOTIFICATION_TYPES, default="info")
    is_read = models.BooleanField(default=False, db_index=True)
    link = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = "notifications"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "is_read", "-created_at"], name="idx_notif_user_read_dt"),
        ]


class UserConsentRecord(models.Model):
    CONSENT_TYPES = [
        ("resume_recruiter_visibility", "Resume Recruiter Visibility"),
        ("profile_search_visibility", "Candidate Search Visibility"),
        ("data_processing", "Resume & ML Analysis Processing"),
        ("institution_sharing", "Institution Placement Sharing"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="consent_records")
    consent_type = models.CharField(max_length=64, choices=CONSENT_TYPES)
    is_granted = models.BooleanField(default=False)
    scope_notes = models.CharField(max_length=255, blank=True, default="")
    granted_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "user_consent_records"
        unique_together = ("user", "consent_type")


class LoginAttempt(models.Model):
    email = models.EmailField(max_length=255, db_index=True)
    ip_address = models.CharField(max_length=64, blank=True, default="")
    user_agent = models.CharField(max_length=255, blank=True, default="")
    success = models.BooleanField(default=False, db_index=True)
    failure_reason = models.CharField(max_length=150, blank=True, default="")
    attempted_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = "login_attempts"
        ordering = ["-attempted_at"]
        indexes = [
            models.Index(fields=["email", "success", "-attempted_at"], name="idx_login_email_ok_dt"),
        ]
