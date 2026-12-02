"""Analyze experience and project bullets for action verbs and quantified impact."""
import re
from typing import Dict, List

STRONG_ACTION_VERBS = {
    "architected", "automated", "built", "created", "designed", "developed",
    "engineered", "evaluated", "implemented", "improved", "launched", "led",
    "migrated", "modeled", "optimized", "reduced", "scaled", "trained",
}
METRIC_RE = re.compile(r"(?:\d+(?:\.\d+)?%|\$\d+|\d+\+?\s*(?:users|records|ms|hrs|hours|x))", re.I)


def analyze_resume_bullets(bullets: List[str]) -> Dict[str, object]:
    total = len(bullets)
    if total == 0:
        return {"total_bullets": 0, "action_verb_count": 0, "quantified_count": 0, "impact_ratio": 0.0}

    action_hits = 0
    quantified_hits = 0
    for b in bullets:
        first_word = (b.strip().split() or [""])[0].lower().strip(".,:-")
        if first_word in STRONG_ACTION_VERBS:
            action_hits += 1
        if METRIC_RE.search(b):
            quantified_hits += 1

    return {
        "total_bullets": total,
        "action_verb_count": action_hits,
        "quantified_count": quantified_hits,
        "impact_ratio": round(quantified_hits / total, 2),
    }
