"""Generate reproducible synthetic market demand benchmark CSVs for analyst testing."""
import csv
from pathlib import Path

SAMPLE_ROWS = [
    ("Python", "Data Scientist", "Data Science", "Bengaluru", "2026-11", 255, 1280000, 15.8),
    ("SQL", "Data Analyst", "Data & Analytics", "Hyderabad", "2026-11", 220, 990000, 12.4),
    ("Large Language Models", "AI Engineer", "AI & Machine Learning", "Bengaluru", "2026-11", 185, 1900000, 38.0),
    ("React", "Frontend React Developer", "Web Engineering", "Pune", "2026-11", 192, 1120000, 14.5),
    ("Docker", "DevOps Engineer", "Cloud Infrastructure", "Mumbai", "2026-11", 168, 1380000, 17.1),
]


def write_benchmark_csv(output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["skill", "job_role", "industry", "location", "period_month", "job_postings_count", "avg_salary", "growth_rate"])
        writer.writerows(SAMPLE_ROWS)


if __name__ == "__main__":
    write_benchmark_csv(Path(__file__).parent / "sample_market_demand_nov2026.csv")
