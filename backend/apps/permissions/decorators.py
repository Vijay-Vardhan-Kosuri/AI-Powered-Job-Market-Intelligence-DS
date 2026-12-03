"""Service-layer permission assertion helpers."""
from rest_framework.exceptions import PermissionDenied
from apps.permissions.services import user_has_permission


def assert_user_permission(user, perm_code: str):
    if not user_has_permission(user, perm_code):
        raise PermissionDenied(f"Missing required permission: {perm_code}")
