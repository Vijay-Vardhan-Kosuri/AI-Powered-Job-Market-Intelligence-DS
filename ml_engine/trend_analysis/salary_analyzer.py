"""Salary distribution, IQR outlier detection, and regional benchmark analysis."""
from typing import Dict, List
import numpy as np
import pandas as pd


def analyze_salary_distribution(salaries: List[float]) -> Dict[str, object]:
    clean = pd.Series([float(s) for s in salaries if s is not None and float(s) > 0])
    if clean.empty:
        return {"count": 0, "median": None, "p25": None, "p75": None, "iqr": None, "outliers": []}

    p25 = float(np.percentile(clean, 25))
    median = float(np.percentile(clean, 50))
    p75 = float(np.percentile(clean, 75))
    iqr = p75 - p25
    lower_bound = p25 - 1.5 * iqr
    upper_bound = p75 + 1.5 * iqr
    outliers = [int(v) for v in clean[(clean < lower_bound) | (clean > upper_bound)].tolist()]

    return {
        "count": int(len(clean)),
        "median": int(round(median)),
        "p25": int(round(p25)),
        "p75": int(round(p75)),
        "iqr": int(round(iqr)),
        "outliers": outliers,
    }
