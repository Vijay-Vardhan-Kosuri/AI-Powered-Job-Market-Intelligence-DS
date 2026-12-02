"""Normalize academic degree strings and extract GPA/CGPA scores."""
import re
from typing import Dict, List, Optional

DEGREE_LEVEL_MAP = [
    (re.compile(r"\b(ph\.?d|doctorate)\b", re.I), "Doctorate"),
    (re.compile(r"\b(m\.?tech|m\.?e\.?|m\.?sc|mca|mba|master(?:'s)?)\b", re.I), "Master's Degree"),
    (re.compile(r"\b(b\.?tech|b\.?e\.?|b\.?sc|bca|bba|bachelor(?:'s)?)\b", re.I), "Bachelor's Degree"),
    (re.compile(r"\b(diploma|associate)\b", re.I), "Diploma / Associate"),
]
CGPA_RE = re.compile(r"(?:cgpa|gpa)\s*[:\-]?\s*(\d+(?:\.\d+)?)(?:\s*/\s*(\d+(?:\.\d+)?))?", re.I)


def normalize_education_entries(lines: List[str]) -> Dict[str, Optional[object]]:
    highest_level: Optional[str] = None
    best_rank = 0
    rank_order = {"Diploma / Associate": 1, "Bachelor's Degree": 2, "Master's Degree": 3, "Doctorate": 4}
    cgpa_val: Optional[float] = None

    for line in lines:
        for pat, label in DEGREE_LEVEL_MAP:
            if pat.search(line) and rank_order[label] > best_rank:
                best_rank = rank_order[label]
                highest_level = label
        m = CGPA_RE.search(line)
        if m and cgpa_val is None:
            cgpa_val = float(m.group(1))

    return {"highest_degree": highest_level, "cgpa": cgpa_val, "raw_entries_count": len(lines)}
