"""Centralized RBAC resolution, role/permission catalog, and protection guards."""
from typing import Dict, List, Set
from django.db import transaction
from apps.permissions.models import Permission, Role, RolePermission, UserPermission, UserRole

ROLE_DEFINITIONS = [
    ("super_admin", "Super Admin", 1, "Unrestricted owner and developer authority over the entire platform."),
    ("platform_admin", "Platform Admin", 2, "Daily platform operations, employer verification, and job moderation."),
    ("institution_admin", "Institution Admin / Placement Officer", 3, "Manages students and placement readiness within their institution."),
    ("career_counselor", "Career Counselor", 4, "Guides assigned students on resumes, skill gaps, and learning paths."),
    ("recruiter", "Recruiter / Employer", 5, "Posts jobs, reviews applicants, and manages recruitment pipelines."),
    ("market_analyst", "Market Intelligence Analyst", 6, "Manages datasets, market trends, clustering, and ML evaluation."),
    ("candidate", "Student / Candidate", 7, "Uploads resumes, explores career recommendations, and applies to jobs."),
]

PERMISSION_DEFINITIONS = [
    # Users & RBAC
    ("users.view", "View Users", "users"),
    ("users.manage", "Create/Update/Deactivate Users", "users"),
    ("users.delete", "Delete Users", "users"),
    ("roles.manage", "Manage Roles & Permissions", "permissions"),
    ("system.config", "Manage System Configurations & Modules", "system"),
    ("audit.view", "View Audit Logs & Security Monitoring", "security"),
    # Institutions & Counseling
    ("institutions.manage", "Manage All Institutions", "institutions"),
    ("institution.students.manage", "Manage Own Institution Students", "institutions"),
    ("institution.analytics.view", "View Own Institution Analytics", "institutions"),
    ("counseling.students.view", "View Assigned Student Profiles & Reports", "counseling"),
    ("counseling.notes.manage", "Manage Counselor Notes & Sessions", "counseling"),
    # Employers & Jobs
    ("employers.verify", "Verify Employer Accounts", "recruiters"),
    ("jobs.moderate", "Approve/Reject/Moderate Job Postings", "jobs"),
    ("jobs.manage_own", "Create/Edit/Deactivate Own Job Postings", "jobs"),
    ("applications.manage_own", "Review & Update Applicants for Own Jobs", "jobs"),
    ("candidates.search_consented", "Search Consented Candidates", "recruiters"),
    ("recruiters.analytics.view", "View Own Recruitment Analytics", "recruiters"),
    # Candidates
    ("candidate.profile.manage", "Manage Own Candidate Profile & Consent", "candidates"),
    ("resumes.upload", "Upload & Manage Own Resumes", "resumes"),
    ("resumes.view_all", "View All Resume Analyses", "resumes"),
    ("recommendations.view", "View Career Recommendations & Skill Gaps", "recommendations"),
    ("learning.manage", "Manage Learning Paths & Progress", "learning"),
    ("jobs.apply", "Save & Apply for Jobs", "jobs"),
    # Skills, Market Intelligence & ML
    ("skills.manage", "Manage Skill Taxonomy & Job Categories", "skills"),
    ("market.datasets.manage", "Import & Clean Market Datasets", "market_intelligence"),
    ("market.analytics.view", "View Market Intelligence & Trends", "market_intelligence"),
    ("ml.models.view", "View ML Models & Evaluation Reports", "ml_management"),
    ("ml.models.train", "Configure & Trigger ML Model Training", "ml_management"),
    # Platform Ops & Analytics
    ("platform.analytics.view", "View Platform Analytics", "analytics"),
    ("support.manage", "Manage Support Requests & Content Moderation", "support"),
]

ROLE_DEFAULT_PERMISSIONS: Dict[str, List[str]] = {
    "super_admin": [p[0] for p in PERMISSION_DEFINITIONS],
    "platform_admin": [
        "users.view",
        "users.manage",
        "employers.verify",
        "jobs.moderate",
        "skills.manage",
        "platform.analytics.view",
        "support.manage",
        "market.analytics.view",
    ],
    "institution_admin": [
        "institution.students.manage",
        "institution.analytics.view",
        "market.analytics.view",
    ],
    "career_counselor": [
        "counseling.students.view",
        "counseling.notes.manage",
        "market.analytics.view",
    ],
    "recruiter": [
        "jobs.manage_own",
        "applications.manage_own",
        "candidates.search_consented",
        "recruiters.analytics.view",
        "market.analytics.view",
    ],
    "market_analyst": [
        "market.datasets.manage",
        "market.analytics.view",
        "ml.models.view",
        "skills.manage",
    ],
    "candidate": [
        "candidate.profile.manage",
        "resumes.upload",
        "recommendations.view",
        "learning.manage",
        "jobs.apply",
        "market.analytics.view",
    ],
}


@transaction.atomic
def bootstrap_rbac_catalog():
    """Idempotently seed all roles, permissions, and default role-permission mappings."""
    roles_by_code = {}
    for code, name, level, desc in ROLE_DEFINITIONS:
        role, _ = Role.objects.update_or_create(
            code=code,
            defaults={"name": name, "hierarchy_level": level, "description": desc, "is_system_role": True},
        )
        roles_by_code[code] = role

    perms_by_code = {}
    for code, name, module in PERMISSION_DEFINITIONS:
        perm, _ = Permission.objects.update_or_create(
            code=code,
            defaults={"name": name, "module": module},
        )
        perms_by_code[code] = perm

    for role_code, perm_codes in ROLE_DEFAULT_PERMISSIONS.items():
        role = roles_by_code[role_code]
        for p_code in perm_codes:
            if p_code in perms_by_code:
                RolePermission.objects.get_or_create(role=role, permission=perms_by_code[p_code])


def is_super_admin(user) -> bool:
    if not user or not user.is_authenticated:
        return False
    return bool(
        getattr(user, "is_protected_super_admin", False)
        or getattr(user, "primary_role_code", "") == "super_admin"
        or getattr(user, "is_superuser", False)
    )


def get_user_roles(user) -> List[str]:
    if not user or not user.is_authenticated:
        return []
    roles = list(
        UserRole.objects.filter(user=user, is_active=True, role__is_active=True)
        .values_list("role__code", flat=True)
    )
    if user.primary_role_code and user.primary_role_code not in roles:
        roles.append(user.primary_role_code)
    return roles


def get_user_permissions(user) -> Set[str]:
    if not user or not user.is_authenticated or not user.is_active:
        return set()
    if is_super_admin(user):
        all_codes = set(Permission.objects.values_list("code", flat=True))
        all_codes.update(p[0] for p in PERMISSION_DEFINITIONS)
        return all_codes

    role_codes = get_user_roles(user)
    perms = set(
        RolePermission.objects.filter(role__code__in=role_codes, role__is_active=True)
        .values_list("permission__code", flat=True)
    )
    # Fallback to static defaults if RolePermission rows aren't populated yet
    if not perms:
        for rc in role_codes:
            perms.update(ROLE_DEFAULT_PERMISSIONS.get(rc, []))

    # Apply per-user overrides
    for up in UserPermission.objects.filter(user=user).select_related("permission"):
        if up.is_allowed:
            perms.add(up.permission.code)
        else:
            perms.discard(up.permission.code)
    return perms


def user_has_permission(user, perm_code: str) -> bool:
    if is_super_admin(user):
        return True
    return perm_code in get_user_permissions(user)
