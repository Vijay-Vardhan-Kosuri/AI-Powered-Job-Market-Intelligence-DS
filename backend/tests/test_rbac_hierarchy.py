"""Unit tests for RBAC hierarchy guards and feature flags."""
from django.test import TestCase
from apps.accounts.models import User
from apps.permissions.feature_flags import is_module_enabled
from apps.permissions.hierarchy import can_actor_manage_target
from apps.permissions.models import ModuleToggle


class RbacHierarchyTests(TestCase):
    def test_platform_admin_cannot_manage_super_admin(self):
        sa = User.objects.create_superuser(email="sa2@demo.local", password="Password@123", full_name="SA")
        pa = User.objects.create_user(email="pa2@demo.local", password="Password@123", full_name="PA", primary_role_code="platform_admin")
        cand = User.objects.create_user(email="c2@demo.local", password="Password@123", full_name="Cand", primary_role_code="candidate")

        self.assertFalse(can_actor_manage_target(pa, sa))
        self.assertTrue(can_actor_manage_target(sa, pa))
        self.assertTrue(can_actor_manage_target(pa, cand))

    def test_module_toggle_lookup(self):
        ModuleToggle.objects.create(module_key="ml_training", module_name="ML Training", is_enabled=False)
        self.assertFalse(is_module_enabled("ml_training"))
        self.assertTrue(is_module_enabled("unconfigured_module", default=True))
