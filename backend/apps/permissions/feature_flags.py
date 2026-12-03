"""Runtime feature toggle lookup helpers."""
from apps.permissions.models import ModuleToggle


def is_module_enabled(module_key: str, default: bool = True) -> bool:
    toggle = ModuleToggle.objects.filter(module_key=module_key).first()
    if toggle is None:
        return default
    return bool(toggle.is_enabled)
