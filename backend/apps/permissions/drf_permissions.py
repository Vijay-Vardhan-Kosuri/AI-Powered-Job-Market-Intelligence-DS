"""DRF permission classes enforcing backend RBAC on every protected API endpoint."""
from rest_framework.permissions import BasePermission
from apps.permissions.services import get_user_roles, is_super_admin, user_has_permission


class HasCareerScopePermission(BasePermission):
    """Checks `view.required_permission` or `view.permission_map[request.method]`."""

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if is_super_admin(user):
            return True

        perm_map = getattr(view, "permission_map", None)
        if perm_map and request.method in perm_map:
            required = perm_map[request.method]
        else:
            required = getattr(view, "required_permission", None)

        if not required:
            return True
        if isinstance(required, (list, tuple, set)):
            return any(user_has_permission(user, p) for p in required)
        return user_has_permission(user, required)


class HasRoleAccess(BasePermission):
    """Checks `view.allowed_roles` while always granting Super Admin unrestricted access."""

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if is_super_admin(user):
            return True
        allowed = getattr(view, "allowed_roles", None)
        if not allowed:
            return True
        user_roles = set(get_user_roles(user))
        return bool(user_roles & set(allowed))


class IsSuperAdminOnly(BasePermission):
    def has_permission(self, request, view):
        return is_super_admin(request.user) and request.user.is_active
