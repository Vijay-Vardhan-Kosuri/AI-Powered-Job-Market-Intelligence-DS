"""Query parameter parsing helpers for public job search."""
from typing import Optional, Tuple


def normalize_salary_range(min_val, max_val) -> Tuple[Optional[int], Optional[int]]:
    lo = int(min_val) if min_val not in (None, "") else None
    hi = int(max_val) if max_val not in (None, "") else None
    if lo is not None and hi is not None and lo > hi:
        lo, hi = hi, lo
    return lo, hi


def parse_experience_filter(raw_exp) -> Optional[float]:
    if raw_exp in (None, ""):
        return None
    try:
        val = float(raw_exp)
        return max(0.0, min(val, 40.0))
    except (TypeError, ValueError):
        return None
