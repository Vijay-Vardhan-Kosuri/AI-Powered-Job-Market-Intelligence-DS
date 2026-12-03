"""Recruitment funnel conversion metrics."""
from typing import Dict


def compute_funnel_conversion_rates(
    total_apps: int,
    shortlisted: int,
    interviewed: int,
    offered: int,
) -> Dict[str, float]:
    if total_apps <= 0:
        return {"shortlist_rate": 0.0, "interview_rate": 0.0, "offer_rate": 0.0}
    return {
        "shortlist_rate": round((shortlisted / total_apps) * 100.0, 1),
        "interview_rate": round((interviewed / total_apps) * 100.0, 1),
        "offer_rate": round((offered / total_apps) * 100.0, 1),
    }
