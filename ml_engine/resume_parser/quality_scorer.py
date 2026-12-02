"""Structural resume completeness & quality diagnostics."""
from typing import Any, Dict, List


def score_resume_structure(sections: Dict[str, Any], extracted_skills: List[Dict]) -> Dict[str, Any]:
    """Compute a 0-100 structural completeness score with actionable suggestions."""
    score = 0
    tips: List[str] = []

    if sections.get("education"):
        score += 20
    else:
        tips.append("Add a clearly labeled Education section with degree and graduation year.")

    if sections.get("experience"):
        score += 25
    else:
        tips.append("Include internships or work experience with measurable outcomes.")

    if sections.get("projects"):
        score += 20
    else:
        tips.append("Add 2-3 technical projects describing tools and results.")

    if sections.get("certifications"):
        score += 10
    else:
        tips.append("List relevant certifications or verified coursework if available.")

    skill_count = len(extracted_skills)
    skill_pts = min(25, skill_count * 3)
    score += skill_pts
    if skill_count < 5:
        tips.append("Include a dedicated Technical Skills section listing core tools and languages.")

    return {
        "structural_score": min(100, score),
        "skills_detected": skill_count,
        "suggestions": tips,
    }
