"""CSV placement readiness report generator for Institution Admins."""
import csv
import io
from typing import Dict, List


def build_institution_csv_summary(student_rows: List[Dict]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["full_name", "email", "degree", "target_role", "readiness_score", "placement_status"])
    for row in student_rows:
        writer.writerow([
            row.get("full_name", ""),
            row.get("email", ""),
            row.get("degree", ""),
            row.get("target_role", ""),
            row.get("career_readiness_score", 0.0),
            row.get("placement_status", "seeking"),
        ])
    return buf.getvalue()
