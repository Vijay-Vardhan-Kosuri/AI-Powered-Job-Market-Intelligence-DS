"""CSV row sanitization helpers for market demand ingestion."""
from typing import Dict


def sanitize_csv_row(row: Dict[str, str]) -> Dict[str, object]:
    skill = (row.get("skill") or "").strip()
    industry = (row.get("industry") or "Technology").strip()
    location = (row.get("location") or "Remote").strip()
    period_month = (row.get("period_month") or "2026-10").strip()
    count = max(0, int(float(row.get("job_postings_count") or 0)))
    salary = int(float(row["avg_salary"])) if row.get("avg_salary") else None
    growth = float(row.get("growth_rate") or 0.0)
    return {
        "skill": skill,
        "industry": industry,
        "location": location,
        "period_month": period_month,
        "job_postings_count": count,
        "avg_salary": salary,
        "growth_rate": growth,
    }
