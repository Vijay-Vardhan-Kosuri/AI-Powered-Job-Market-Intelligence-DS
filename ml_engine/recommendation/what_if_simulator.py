"""Simulate compatibility score uplift when acquiring target missing skills."""
from typing import Dict, List
from ml_engine.recommendation.engine import score_candidate_for_target


def simulate_skill_uplift(
    current_skills: List[str],
    candidate_skills_to_learn: List[str],
    required_skills: List[str],
    preferred_skills: List[str],
    target_description: str,
    candidate_text: str = "",
    experience_years: float = 1.0,
) -> Dict[str, object]:
    baseline = score_candidate_for_target(
        candidate_skills=current_skills,
        candidate_text=candidate_text,
        candidate_experience_years=experience_years,
        candidate_education="Bachelor's Degree",
        required_skills=required_skills,
        preferred_skills=preferred_skills,
        target_description=target_description,
    )
    projected_skills = list(dict.fromkeys(current_skills + candidate_skills_to_learn))
    projected = score_candidate_for_target(
        candidate_skills=projected_skills,
        candidate_text=candidate_text,
        candidate_experience_years=experience_years,
        candidate_education="Bachelor's Degree",
        required_skills=required_skills,
        preferred_skills=preferred_skills,
        target_description=target_description,
    )
    return {
        "baseline_score": baseline["compatibility_score"],
        "projected_score": projected["compatibility_score"],
        "uplift_points": round(projected["compatibility_score"] - baseline["compatibility_score"], 1),
        "simulated_skills_added": candidate_skills_to_learn,
    }
