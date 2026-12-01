from django.utils import timezone
from rest_framework import generics, status, views
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import Notification, User, UserConsentRecord
from apps.accounts.serializers import (
    LoginSerializer,
    NotificationSerializer,
    RegisterSerializer,
    UserConsentRecordSerializer,
    UserSummarySerializer,
)
from apps.audit.services import log_audit_event
from apps.candidates.models import StudentProfile
from apps.institutions.models import Institution
from apps.permissions.drf_permissions import HasCareerScopePermission
from apps.permissions.models import Role, UserRole
from apps.permissions.services import is_super_admin
from apps.recruiters.models import CompanyProfile, RecruiterProfile


class RegisterView(views.APIView):
    permission_classes = [AllowAny]
    throttle_scope = "auth"

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        log_audit_event(
            actor=user,
            action="USER_REGISTERED",
            resource_type="User",
            resource_id=user.id,
            request=request,
            status_code=201,
        )
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSummarySerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(views.APIView):
    permission_classes = [AllowAny]
    throttle_scope = "auth"

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)


class LogoutView(views.APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        log_audit_event(
            actor=request.user,
            action="USER_LOGOUT",
            resource_type="User",
            resource_id=request.user.id,
            request=request,
        )
        return Response({"message": "Logged out successfully."})


class MeView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSummarySerializer(request.user).data)

    def patch(self, request):
        user = request.user
        full_name = request.data.get("full_name")
        phone = request.data.get("phone")
        if full_name is not None:
            user.full_name = full_name.strip() or user.full_name
        if phone is not None:
            user.phone = phone.strip()
        user.save()
        return Response(UserSummarySerializer(user).data)


class NotificationListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)


class NotificationMarkReadView(views.APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk=None):
        if pk:
            Notification.objects.filter(user=request.user, pk=pk).update(is_read=True)
        else:
            Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return Response({"status": "ok"})


class ConsentManagementView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        records = UserConsentRecord.objects.filter(user=request.user)
        return Response(UserConsentRecordSerializer(records, many=True).data)

    def put(self, request):
        consent_type = request.data.get("consent_type")
        is_granted = bool(request.data.get("is_granted", False))
        scope_notes = request.data.get("scope_notes", "")
        valid_types = {c[0] for c in UserConsentRecord.CONSENT_TYPES}
        if consent_type not in valid_types:
            return Response({"detail": "Invalid consent_type."}, status=status.HTTP_400_BAD_REQUEST)

        now = timezone.now()
        record, _ = UserConsentRecord.objects.update_or_create(
            user=request.user,
            consent_type=consent_type,
            defaults={
                "is_granted": is_granted,
                "scope_notes": scope_notes,
                "granted_at": now if is_granted else None,
                "revoked_at": None if is_granted else now,
            },
        )

        # Keep StudentProfile consent flags synced
        profile = getattr(request.user, "student_profile", None)
        if profile:
            if consent_type == "resume_recruiter_visibility":
                profile.resume_public_consent = is_granted
                profile.save(update_fields=["resume_public_consent"])
            elif consent_type == "profile_search_visibility":
                profile.recruiter_search_consent = is_granted
                profile.save(update_fields=["recruiter_search_consent"])

        log_audit_event(
            actor=request.user,
            action="CONSENT_UPDATED",
            resource_type="UserConsentRecord",
            resource_id=record.id,
            request=request,
            details={"consent_type": consent_type, "is_granted": is_granted},
        )
        return Response(UserConsentRecordSerializer(record).data)


class AdminUserManagementView(views.APIView):
    """Super Admin & Platform Admin user administration with strict Super Admin protection."""
    permission_classes = [HasCareerScopePermission]
    permission_map = {
        "GET": "users.view",
        "POST": "users.manage",
        "PATCH": "users.manage",
        "DELETE": "users.delete",
    }

    def get(self, request):
        role_filter = request.query_params.get("role")
        search = request.query_params.get("search", "").strip()
        qs = User.objects.all()
        if role_filter:
            qs = qs.filter(primary_role_code=role_filter)
        if search:
            qs = qs.filter(full_name__icontains=search) | qs.filter(email__icontains=search)
        return Response(UserSummarySerializer(qs[:200], many=True).data)

    def post(self, request):
        email = (request.data.get("email") or "").strip().lower()
        password = request.data.get("password") or "ChangeMe@2026"
        full_name = (request.data.get("full_name") or "").strip()
        role_code = request.data.get("role") or "candidate"

        if not email or not full_name:
            return Response({"detail": "email and full_name are required."}, status=400)
        if User.objects.filter(email=email).exists():
            return Response({"detail": "Email already exists."}, status=400)

        # Only Super Admin can create Super Admin or Platform Admin accounts
        if role_code in ("super_admin", "platform_admin") and not is_super_admin(request.user):
            return Response(
                {"detail": "Only Super Admin can create Super Admin or Platform Admin accounts."},
                status=status.HTTP_403_FORBIDDEN,
            )

        user = User.objects.create_user(
            email=email,
            password=password,
            full_name=full_name,
            phone=(request.data.get("phone") or "").strip(),
            primary_role_code=role_code,
            is_active=bool(request.data.get("is_active", True)),
            is_staff=role_code in ("super_admin", "platform_admin"),
            is_superuser=(role_code == "super_admin"),
            is_protected_super_admin=(role_code == "super_admin"),
        )
        role_obj = Role.objects.filter(code=role_code).first()
        if role_obj:
            UserRole.objects.get_or_create(user=user, role=role_obj, defaults={"assigned_by": request.user})

        if role_code == "candidate":
            inst_id = request.data.get("institution_id")
            inst = Institution.objects.filter(id=inst_id).first() if inst_id else None
            StudentProfile.objects.get_or_create(user=user, defaults={"institution": inst})
        elif role_code == "recruiter":
            from django.utils.text import slugify
            c_name = request.data.get("company_name") or f"{full_name} Company"
            company, _ = CompanyProfile.objects.get_or_create(
                slug=slugify(c_name)[:180] or f"comp-{user.id}",
                defaults={"name": c_name},
            )
            RecruiterProfile.objects.get_or_create(user=user, defaults={"company": company})

        log_audit_event(
            actor=request.user,
            action="ADMIN_USER_CREATED",
            resource_type="User",
            resource_id=user.id,
            target_user=user,
            request=request,
            status_code=201,
            details={"role": role_code},
        )
        return Response(UserSummarySerializer(user).data, status=status.HTTP_201_CREATED)

    def patch(self, request, pk=None):
        target = User.objects.filter(pk=pk).first()
        if not target:
            return Response({"detail": "User not found."}, status=404)

        # Protect Super Admin from lower-level administrators
        if is_super_admin(target) and not is_super_admin(request.user):
            return Response(
                {"detail": "Platform Admins or lower roles cannot modify Super Admin."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if is_super_admin(target) and request.data.get("is_active") is False:
            return Response(
                {"detail": "Protected Super Admin account cannot be deactivated."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if "full_name" in request.data:
            target.full_name = request.data["full_name"]
        if "phone" in request.data:
            target.phone = request.data["phone"]
        if "is_active" in request.data:
            target.is_active = bool(request.data["is_active"])
        if "role" in request.data:
            new_role = request.data["role"]
            if new_role in ("super_admin", "platform_admin") and not is_super_admin(request.user):
                return Response(
                    {"detail": "Only Super Admin can assign administrative roles."},
                    status=status.HTTP_403_FORBIDDEN,
                )
            if is_super_admin(target) and new_role != "super_admin":
                return Response(
                    {"detail": "Protected Super Admin role cannot be downgraded."},
                    status=status.HTTP_403_FORBIDDEN,
                )
            target.primary_role_code = new_role
            role_obj = Role.objects.filter(code=new_role).first()
            if role_obj:
                UserRole.objects.filter(user=target).update(is_active=False)
                UserRole.objects.update_or_create(
                    user=target, role=role_obj, defaults={"is_active": True, "assigned_by": request.user}
                )
        target.save()
        log_audit_event(
            actor=request.user,
            action="ADMIN_USER_UPDATED",
            resource_type="User",
            resource_id=target.id,
            target_user=target,
            request=request,
        )
        return Response(UserSummarySerializer(target).data)

    def delete(self, request, pk=None):
        target = User.objects.filter(pk=pk).first()
        if not target:
            return Response({"detail": "User not found."}, status=404)
        if is_super_admin(target):
            return Response(
                {"detail": "Super Admin account is protected and cannot be deleted."},
                status=status.HTTP_403_FORBIDDEN,
            )
        target_id = target.id
        target_email = target.email
        target.delete()
        log_audit_event(
            actor=request.user,
            action="ADMIN_USER_DELETED",
            resource_type="User",
            resource_id=target_id,
            request=request,
            details={"email": target_email},
        )
        return Response(status=status.HTTP_204_NO_CONTENT)
