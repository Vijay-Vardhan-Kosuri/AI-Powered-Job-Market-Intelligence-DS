"""Multi-word technical phrase normalization and category grouping helpers."""
import re
from typing import Dict, List


def normalize_skill_token(term: str) -> str:
    cleaned = re.sub(r"[\s_]+", " ", (term or "").strip().lower())
    return cleaned.replace("node js", "node.js").replace("power bi", "power bi")


def match_compound_phrases(text: str, phrases: List[str]) -> List[str]:
    norm_text = normalize_skill_token(text)
    found = []
    for phrase in phrases:
        p_norm = normalize_skill_token(phrase)
        if p_norm and re.search(rf"(?<![a-z0-9]){re.escape(p_norm)}(?![a-z0-9])", norm_text):
            found.append(phrase)
    return found


def summarize_skills_by_category(extracted: List[Dict]) -> Dict[str, List[str]]:
    grouped: Dict[str, List[str]] = {}
    for item in extracted:
        cat = item.get("category_name") or "General"
        name = item.get("skill_name")
        if name:
            grouped.setdefault(cat, [])
            if name not in grouped[cat]:
                grouped[cat].append(name)
    return grouped
