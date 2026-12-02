"""Validate uploaded job-market CSV datasets prior to ingestion and training."""
from typing import Dict, List
import pandas as pd

REQUIRED_COLUMNS = {"skill", "industry", "location", "period_month", "job_postings_count"}


def validate_market_dataframe(df: pd.DataFrame) -> Dict[str, object]:
    errors: List[str] = []
    missing_cols = sorted(REQUIRED_COLUMNS - set(df.columns))
    if missing_cols:
        errors.append(f"Missing required columns: {', '.join(missing_cols)}")
        return {"is_valid": False, "row_count": len(df), "errors": errors}

    if df["skill"].isna().any():
        errors.append("Dataset contains rows with empty skill values.")
    counts = pd.to_numeric(df["job_postings_count"], errors="coerce")
    if counts.isna().any() or (counts <= 0).any():
        errors.append("job_postings_count must contain positive numeric values.")

    return {"is_valid": len(errors) == 0, "row_count": int(len(df)), "errors": errors}
