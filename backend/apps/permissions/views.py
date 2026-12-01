from rest_framework import status, views
from rest_framework.response import Response

from apps.accounts.models import User
from apps.audit.services import log_audit_event
from apps.permissions.drf_permissions import HasCareerScopePermission, IsSuperAdminOnly
from apps.permissions.models import (
    ModuleToggle,
    Permission,
    Role,
    RolePermission,
    SystemConfiguration,
    UserPermission,
)
from apps.permissions.services import is_super_admin


class RolePermissionMatrixView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "roles.manage"

    def get(self, request):
        roles = Role.objects.prefetch_related("role_permissions__permission").all()
        perms = Permission.objects.all()
        role_data = [
            {
                "id": r.id,
                "code": r.code,
                "name": r.name,
                "description": r.description,
                "hierarchy_level": r.hierarchy_level,
                "is_system_role": r.is_system_role,
                "permissions": [rp.permission.code for rp in r.role_permissions.all()],
            }
            for r in roles
        ]
        perm_data = [
            {"id": p.id, "code": p.code, "name": p.name, "module": p.module}
            for p in perms
        ]
        return Response({"roles": role_data, "permissions": perm_data})

    def post(self, request):
        """Toggle or assign a permission to a role (Super Admin cannot be restricted)."""
        role_code = request.data.get("role_code")
        permission_code = request.data.get("permission_code")
        grant = bool(request.data.get("grant", True))

        if role_code == "super_admin" and not grant:
            return Response(
                {"detail": "Super Admin permissions cannot be revoked."},
                status=status.HTTP_403_FORBIDDEN,
            )

        role = Role.objects.filter(code=role_code).first()
        perm = Permission.objects.filter(code=permission_code).first()
        if not role or not perm:
            return Response({"detail": "Role or Permission not found."}, status=404)

        if grant:
            RolePermission.objects.get_or_create(role=role, permission=perm)
        else:
            RolePermission.objects.filter(role=role, permission=perm).delete()

        log_audit_event(
            actor=request.user,
            action="ROLE_PERMISSION_UPDATED",
            resource_type="RolePermission",
            resource_id=f"{role_code}:{permission_code}",
            request=request,
            details={"grant": grant},
        )
        return Response({"role_code": role_code, "permission_code": permission_code, "granted": grant})


class UserDirectPermissionView(views.APIView):
    permission_classes = [IsSuperAdminOnly]

    def get(self, request, user_id):
        user = User.objects.filter(pk=user_id).first()
        if not user:
            return Response({"detail": "User not found."}, status=404)
        overrides = [
            {
                "id": up.id,
                "permission_code": up.permission.code,
                "is_allowed": up.is_allowed,
                "assigned_at": up.assigned_at,
            }
            for up in UserPermission.objects.filter(user=user).select_related("permission")
        ]
        return Response({"user_id": user.id, "overrides": overrides})

    def post(self, request, user_id):
        user = User.objects.filter(pk=user_id).first()
        perm = Permission.objects.filter(code=request.data.get("permission_code")).first()
        if not user or not perm:
            return Response({"detail": "User or Permission not found."}, status=404)
        if is_super_admin(user):
            return Response({"detail": "Super Admin already has unrestricted permissions."}, status=400)

        is_allowed = bool(request.data.get("is_allowed", True))
        up, _ = UserPermission.objects.update_or_create(
            user=user,
            permission=perm,
            defaults={"is_allowed": is_allowed, "assigned_by": request.user},
        )
        log_audit_event(
            actor=request.user,
            action="USER_PERMISSION_OVERRIDDEN",
            resource_type="UserPermission",
            resource_id=up.id,
            target_user=user,
            request=request,
            details={"permission": perm.code, "is_allowed": is_allowed},
        )
        return Response({"permission_code": perm.code, "is_allowed": is_allowed})


class SystemConfigurationView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "system.config"

    def get(self, request):
        configs = [
            {
                "id": c.id,
                "key": c.key,
                "value": c.value,
                "value_type": c.value_type,
                "category": c.category,
                "description": c.description,
                "is_protected": c.is_protected,
                "updated_at": c.updated_at,
            }
            for c in SystemConfiguration.objects.all()
        ]
        modules = [
            {
                "id": m.id,
                "module_key": m.module_key,
                "module_name": m.module_name,
                "is_enabled": m.is_enabled,
                "description": m.description,
                "updated_at": m.updated_at,
            }
            for m in ModuleToggle.objects.all()
        ]
        return Response({"configurations": configs, "modules": modules})

    def put(self, request):
        if "module_key" in request.data:
            mod = ModuleToggle.objects.filter(module_key=request.data["module_key"]).first()
            if not mod:
                return Response({"detail": "Module not found."}, status=404)
            mod.is_enabled = bool(request.data.get("is_enabled", True))
            mod.updated_by = request.user
            mod.save()
            log_audit_event(
                actor=request.user,
                action="MODULE_TOGGLED",
                resource_type="ModuleToggle",
                resource_id=mod.module_key,
                request=request,
                details={"is_enabled": mod.is_enabled},
            )
            return Response({"module_key": mod.module_key, "is_enabled": mod.is_enabled})

        key = request.data.get("key")
        value = request.data.get("value")
        if not key or value is None:
            return Response({"detail": "key and value are required."}, status=400)
        cfg, _ = SystemConfiguration.objects.update_or_create(
            key=key,
            defaults={
                "value": str(value),
                "value_type": request.data.get("value_type", "string"),
                "category": request.data.get("category", "general"),
                "description": request.data.get("description", ""),
                "updated_by": request.user,
            },
        )
        log_audit_event(
            actor=request.user,
            action="SYSTEM_CONFIG_UPDATED",
            resource_type="SystemConfiguration",
            resource_id=cfg.key,
            request=request,
            details={"value": str(value)},
        )
        return Response({"key": cfg.key, "value": cfg.value})
