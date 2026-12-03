"""Candidate career readiness scoring breakdown and next-step tips."""
from typing import Dict, List


def compute_readiness_components(
    profile_completion_pct: int,
    skills_count: int,
    avg_compatibility: float,
    completed_learning_count: int,
) -> Dict[str, float]:
    profile_pts = round(profile_completion_pct * 0.25, 1)
    skills_pts = round(min(skills_count, 15) / 15.0 * 30.0, 1)
    compat_pts = round(avg_compatibility * 0.30, 1)
    learning_pts = round(min(completed_learning_count, 5) / 5.0 * 15.0, 1)
    total = min(100.0, round(profile_pts + skills_pts + compat_pts + learning_pts, 1))
    return {
        "profile_points": profile_pts,
        "skills_points": skills_pts,
        "compatibility_points": compat_pts,
        "learning_points": learning_pts,
        "total_readiness": total,
    }


def build_readiness_tips(profile_completion_pct: int, skills_count: int, has_resume: bool) -> List[str]:
    tips: List[str] = []
    if not has_resume:
        tips.append("Upload a PDF or DOCX resume to unlock automated skill extraction.")
    if profile_completion_pct < 80:
        tips.append("Complete your headline, degree, and target role to improve profile score.")
    if skills_count < 8:
        tips.append("Add verified technical skills or complete learning milestones.")
    return tips
