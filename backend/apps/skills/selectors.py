"""Normalized lookup selectors for standardized skills and aliases."""
from typing import Dict, Optional
from apps.skills.models import Skill


def build_skill_alias_index() -> Dict[str, Skill]:
    """Map lowercased skill names and aliases to active Skill ORM instances."""
    index: Dict[str, Skill] = {}
    for sk in Skill.objects.select_related("category").filter(is_active=True):
        index[sk.name.strip().lower()] = sk
        for alias in sk.aliases_json or []:
            key = str(alias).strip().lower()
            if key and key not in index:
                index[key] = sk
    return index


def resolve_skill_name(name_or_alias: str, index: Optional[Dict[str, Skill]] = None) -> Optional[Skill]:
    lookup = index if index is not None else build_skill_alias_index()
    return lookup.get((name_or_alias or "").strip().lower())
