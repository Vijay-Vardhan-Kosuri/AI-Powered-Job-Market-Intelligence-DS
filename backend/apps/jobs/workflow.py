"""Validated state machine for job application status transitions."""
from typing import Dict, List

ALLOWED_APPLICATION_TRANSITIONS: Dict[str, List[str]] = {
    "applied": ["under_review", "shortlisted", "rejected", "withdrawn"],
    "under_review": ["shortlisted", "interview", "rejected", "withdrawn"],
    "shortlisted": ["interview", "offered", "rejected"],
    "interview": ["offered", "rejected"],
    "offered": ["withdrawn"],
    "rejected": [],
    "withdrawn": [],
}


def is_valid_transition(current_status: str, next_status: str) -> bool:
    if current_status == next_status:
        return True
    return next_status in ALLOWED_APPLICATION_TRANSITIONS.get(current_status, [])


def get_next_application_stages(current_status: str) -> List[str]:
    return list(ALLOWED_APPLICATION_TRANSITIONS.get(current_status, []))
