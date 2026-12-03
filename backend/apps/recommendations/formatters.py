"""Formatting helpers for top career recommendation summaries."""
from typing import Dict, List


def summarize_top_matches(recommendations: List[Dict], limit: int = 3) -> List[Dict]:
    sorted_recs = sorted(recommendations, key=lambda r: r.get("compatibility_score", 0), reverse=True)
    return [
        {
            "role": r.get("role_title"),
            "score": r.get("compatibility_score"),
            "top_missing": (r.get("missing_required_skills") or [])[:3],
        }
        for r in sorted_recs[:limit]
    ]
