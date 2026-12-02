"""Prerequisite-aware ordering for personalized learning recommendations."""
from typing import Dict, List

PREREQUISITES: Dict[str, List[str]] = {
    "Pandas": ["Python"],
    "NumPy": ["Python"],
    "Scikit-learn": ["Python", "Pandas", "Statistics"],
    "PyTorch": ["Python", "Deep Learning"],
    "TensorFlow": ["Python", "Deep Learning"],
    "Power BI": ["Microsoft Excel", "SQL"],
    "Django": ["Python", "SQL"],
    "React": ["JavaScript", "HTML5", "CSS3"],
    "Kubernetes": ["Docker", "Linux"],
}


def order_learning_skills(missing_skills: List[str], demand_scores: Dict[str, float] = None) -> List[str]:
    scores = demand_scores or {}
    remaining = list(dict.fromkeys(missing_skills))
    ordered: List[str] = []

    while remaining:
        ready = [
            sk for sk in remaining
            if all(p not in remaining for p in PREREQUISITES.get(sk, []))
        ]
        pool = ready if ready else remaining
        pool.sort(key=lambda s: scores.get(s, 50.0), reverse=True)
        chosen = pool[0]
        ordered.append(chosen)
        remaining.remove(chosen)
    return ordered
