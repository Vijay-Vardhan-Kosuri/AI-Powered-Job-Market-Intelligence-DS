from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import LoginAttempt, Notification, User, UserConsentRecord
from apps.audit.services import get_client_ip, log_audit_event
from apps.candidates.models import StudentProfile
from apps.institutions.models import Institution
from apps.permissions.models import Role, UserRole
from apps.permissions.services import get_user_permissions, get_user_roles, is_super_admin
from apps.recruiters.models import CompanyProfile, RecruiterProfile


class UserSummarySerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    initials = serializers.SerializerMethodField()
    is_super_admin = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "phone",
            "primary_role_code",
            "is_active",
            "is_protected_super_admin",
            "is_super_admin",
            "email_verified",
            "initials",
            "roles",
            "permissions",
            "created_at",
            "last_login",
        ]

    def get_roles(self, obj):
        return get_user_roles(obj)

    def get_permissions(self, obj):
        return sorted(list(get_user_permissions(obj)))

    def get_initials(self, obj):
        return obj.get_initials()

    def get_is_super_admin(self, obj):
        return is_super_admin(obj)


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(min_length=8, write_only=True)
    full_name = serializers.CharField(max_length=180)
    phone = serializers.CharField(max_length=32, required=False, allow_blank=True)
    role = serializers.ChoiceField(
        choices=[("candidate", "Candidate"), ("recruiter", "Recruiter")],
        default="candidate",
    )
    company_name = serializers.CharField(max_length=180, required=False, allow_blank=True)
    institution_code = serializers.CharField(max_length=40, required=False, allow_blank=True)

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return email

    def create(self, validated_data):
        role_code = validated_data.pop("role", "candidate")
        company_name = validated_data.pop("company_name", "").strip()
        institution_code = validated_data.pop("institution_code", "").strip()
        password = validated_data.pop("password")

        user = User.objects.create_user(
            email=validated_data["email"],
            password=password,
            full_name=validated_data["full_name"].strip(),
            phone=validated_data.get("phone", "").strip(),
            primary_role_code=role_code,
            is_active=True,
        )

        role_obj = Role.objects.filter(code=role_code).first()
        if role_obj:
            UserRole.objects.get_or_create(user=user, role=role_obj)

        if role_code == "candidate":
            inst = (
                Institution.objects.filter(code__iexact=institution_code).first()
                if institution_code
                else None
            )
            profile = StudentProfile.objects.create(user=user, institution=inst)
            profile.calculate_profile_completion()
            profile.save(update_fields=["profile_completion_pct"])
            UserConsentRecord.objects.get_or_create(
                user=user,
                consent_type="data_processing",
                defaults={"is_granted": True, "granted_at": timezone.now()},
            )
        elif role_code == "recruiter":
            from django.utils.text import slugify
            c_name = company_name or f"{user.full_name} Recruiting"
            base_slug = slugify(c_name)[:180] or f"company-{user.id}"
            company, _ = CompanyProfile.objects.get_or_create(
                slug=base_slug,
                defaults={"name": c_name, "is_verified": False},
            )
            RecruiterProfile.objects.create(user=user, company=company, is_verified=False)

        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        request = self.context.get("request")
        email = attrs["email"].strip().lower()
        password = attrs["password"]
        ip_addr = get_client_ip(request)
        ua = (request.META.get("HTTP_USER_AGENT", "") if request else "")[:255]

        existing_user = User.objects.filter(email=email).first()
        if existing_user and not existing_user.is_active:
            LoginAttempt.objects.create(
                email=email,
                ip_address=ip_addr,
                user_agent=ua,
                success=False,
                failure_reason="Account deactivated",
            )
            raise serializers.ValidationError("This account has been deactivated. Contact an administrator.")

        user = authenticate(request=request, email=email, password=password)
        if not user:
            LoginAttempt.objects.create(
                email=email,
                ip_address=ip_addr,
                user_agent=ua,
                success=False,
                failure_reason="Invalid credentials",
            )
            raise serializers.ValidationError("Invalid email or password.")

        LoginAttempt.objects.create(
            email=email, ip_address=ip_addr, user_agent=ua, success=True
        )
        user.last_login = timezone.now()
        user.save(update_fields=["last_login"])

        refresh = RefreshToken.for_user(user)
        log_audit_event(
            actor=user,
            action="USER_LOGIN",
            resource_type="User",
            resource_id=user.id,
            request=request,
        )
        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": UserSummarySerializer(user).data,
        }


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "title", "message", "notification_type", "is_read", "link", "created_at"]


class UserConsentRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserConsentRecord
        fields = ["id", "consent_type", "is_granted", "scope_notes", "granted_at", "revoked_at", "updated_at"]
