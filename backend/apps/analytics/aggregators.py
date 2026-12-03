"""Cross-module KPI aggregation helpers for role analytics dashboards."""
from typing import Dict


def compute_completion_ratio(completed: int, total: int) -> float:
    if total <= 0:
        return 0.0
    return round((completed / total) * 100.0, 1)


def summarize_platform_health(users_count: int, jobs_count: int, analyses_count: int) -> Dict[str, object]:
    return {
        "users_count": users_count,
        "jobs_count": jobs_count,
        "analyses_count": analyses_count,
        "status": "operational" if users_count >= 0 else "degraded",
    }
