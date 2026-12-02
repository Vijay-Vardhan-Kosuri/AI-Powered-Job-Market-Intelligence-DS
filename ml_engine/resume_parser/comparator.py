"""Compare two parsed resume snapshots to highlight skill and section progress."""
from typing import Dict, List


def compare_resume_snapshots(previous_skills: List[str], current_skills: List[str]) -> Dict[str, List[str]]:
    prev_set = {s.strip() for s in previous_skills if s.strip()}
    curr_set = {s.strip() for s in current_skills if s.strip()}
    return {
        "added_skills": sorted(curr_set - prev_set),
        "retained_skills": sorted(curr_set & prev_set),
        "removed_skills": sorted(prev_set - curr_set),
    }
