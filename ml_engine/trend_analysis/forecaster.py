"""Linear time-series demand slope and directional trend projection."""
from typing import Dict, List
import numpy as np


def forecast_skill_demand_trend(monthly_counts: List[int]) -> Dict[str, object]:
    if len(monthly_counts) < 2:
        return {"slope": 0.0, "direction": "insufficient_data", "next_period_estimate": monthly_counts[-1] if monthly_counts else 0}

    x = np.arange(len(monthly_counts), dtype=float)
    y = np.array(monthly_counts, dtype=float)
    slope, intercept = np.polyfit(x, y, 1)
    next_est = max(0, int(round(slope * len(monthly_counts) + intercept)))
    direction = "rising" if slope > 1.0 else ("declining" if slope < -1.0 else "stable")

    return {
        "slope": round(float(slope), 2),
        "direction": direction,
        "next_period_estimate": next_est,
    }
