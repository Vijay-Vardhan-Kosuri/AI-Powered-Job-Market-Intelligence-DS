"""Role hierarchy checks protecting Super Admin authority."""
from apps.permissions.services import is_super_admin

ROLE_RANKS = {
    "super_admin": 1,
    "platform_admin": 2,
    "institution_admin": 3,
    "career_counselor": 4,
    "recruiter": 5,
    "market_analyst": 6,
    "candidate": 7,
}


def can_actor_manage_target(actor, target_user) -> bool:
    if is_super_admin(actor):
        return True
    if is_super_admin(target_user):
        return False
    actor_rank = ROLE_RANKS.get(getattr(actor, "primary_role_code", "candidate"), 99)
    target_rank = ROLE_RANKS.get(getattr(target_user, "primary_role_code", "candidate"), 99)
    return actor_rank < target_rank
