"""NLP & taxonomy-driven skill identification from resumes and job descriptions."""
import re
from typing import Dict, List


def extract_skills_from_text(text: str, skill_catalog: List[Dict]) -> List[Dict]:
    """
    Match standardized skills and aliases against text using boundary-aware regex.
    skill_catalog entries: {"id": int, "name": str, "category": str, "aliases": list[str]}
    """
    if not text or not skill_catalog:
        return []

    text_lower = text.lower()
    matched: List[Dict] = []
    seen_ids = set()

    for skill in skill_catalog:
        skill_id = skill["id"]
        if skill_id in seen_ids:
            continue

        candidates = [skill["name"]] + list(skill.get("aliases") or [])
        best_match = None
        for term in candidates:
            term_clean = (term or "").strip()
            if not term_clean:
                continue
            escaped = re.escape(term_clean.lower())
            # Use non-alphanumeric boundaries so C++, C#, .NET, Node.js match accurately
            pattern = rf"(?<![a-z0-9]){escaped}(?![a-z0-9])"
            if re.search(pattern, text_lower):
                best_match = term_clean
                break

        if best_match:
            seen_ids.add(skill_id)
            confidence = 0.95 if best_match.lower() == skill["name"].lower() else 0.88
            matched.append(
                {
                    "skill_id": skill_id,
                    "skill_name": skill["name"],
                    "category_name": skill.get("category", "General"),
                    "raw_text_match": best_match,
                    "extraction_method": "nlp_taxonomy_regex",
                    "confidence": confidence,
                }
            )

    return matched
