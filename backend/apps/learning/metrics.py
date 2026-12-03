"""Learning roadmap completion metrics."""
from typing import List


def calculate_roadmap_completion_pct(statuses: List[str]) -> float:
    if not statuses:
        return 0.0
    weights = {"completed": 1.0, "currently_learning": 0.5, "not_started": 0.0}
    total = sum(weights.get(s, 0.0) for s in statuses)
    return round((total / len(statuses)) * 100.0, 1)
