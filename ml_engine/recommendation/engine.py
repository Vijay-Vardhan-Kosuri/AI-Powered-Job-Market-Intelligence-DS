"""Explainable weighted job & career recommendation engine with deterministic fallback."""
from typing import Any, Dict, List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ml_engine.preprocessing.text_cleaner import normalize_for_nlp

DEFAULT_WEIGHTS = {
    "required_skill": 0.40,
    "preferred_skill": 0.20,
    "text_similarity": 0.20,
    "experience": 0.10,
    "education": 0.10,
}

EDUCATION_RANKS = {
    "diploma": 1,
    "associate": 1,
    "bachelor": 2,
    "b.tech": 2,
    "b.e": 2,
    "b.sc": 2,
    "bca": 2,
    "master": 3,
    "m.tech": 3,
    "m.sc": 3,
    "mca": 3,
    "mba": 3,
    "phd": 4,
    "doctorate": 4,
}


def _education_rank(text: str) -> int:
    lower = (text or "").lower()
    best = 2  # default bachelor baseline if unspecified
    matched = False
    for key, rank in EDUCATION_RANKS.items():
        if key in lower:
            best = max(best if matched else 0, rank)
            matched = True
    return best if matched else 1


def compute_text_similarity(candidate_text: str, target_text: str) -> tuple[float, bool]:
    """Compute TF-IDF cosine similarity; fall back to Jaccard token overlap if empty/tiny."""
    c_norm = normalize_for_nlp(candidate_text)
    t_norm = normalize_for_nlp(target_text)
    if not c_norm or not t_norm:
        return 0.0, True
    try:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        matrix = vectorizer.fit_transform([c_norm, t_norm])
        sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
        return max(0.0, min(1.0, sim)), False
    except Exception:
        c_tokens = set(c_norm.split())
        t_tokens = set(t_norm.split())
        if not c_tokens or not t_tokens:
            return 0.0, True
        return len(c_tokens & t_tokens) / len(c_tokens | t_tokens), True


def score_candidate_for_target(
    candidate_skills: List[str],
    candidate_text: str,
    candidate_experience_years: float,
    candidate_education: str,
    required_skills: List[str],
    preferred_skills: List[str],
    target_description: str,
    experience_min: float = 0.0,
    experience_max: float = 5.0,
    education_requirement: str = "Bachelor's Degree",
    weights: Dict[str, float] = None,
) -> Dict[str, Any]:
    """Calculate an explainable compatibility score (0-100) with component breakdown."""
    w = dict(DEFAULT_WEIGHTS)
    if weights:
        w.update(weights)
    total_w = sum(w.values()) or 1.0
    w = {k: v / total_w for k, v in w.items()}

    cand_set = {s.strip().lower(): s.strip() for s in candidate_skills if s.strip()}
    req_clean = [s.strip() for s in required_skills if s.strip()]
    pref_clean = [s.strip() for s in preferred_skills if s.strip()]

    matched_req = [s for s in req_clean if s.lower() in cand_set]
    missing_req = [s for s in req_clean if s.lower() not in cand_set]
    matched_pref = [s for s in pref_clean if s.lower() in cand_set]
    missing_pref = [s for s in pref_clean if s.lower() not in cand_set]

    req_ratio = (len(matched_req) / len(req_clean)) if req_clean else 1.0
    pref_ratio = (len(matched_pref) / len(pref_clean)) if pref_clean else req_ratio

    full_cand_text = f"{candidate_text} {' '.join(candidate_skills)}".strip()
    full_target_text = f"{target_description} {' '.join(req_clean)} {' '.join(pref_clean)}".strip()
    text_sim, is_fallback = compute_text_similarity(full_cand_text, full_target_text)

    if candidate_experience_years >= experience_min:
        if candidate_experience_years <= experience_max + 2:
            exp_ratio = 1.0
        else:
            exp_ratio = 0.85
    else:
        gap = max(0.0, experience_min - candidate_experience_years)
        exp_ratio = max(0.25, 1.0 - (gap * 0.25))

    cand_edu_rank = _education_rank(candidate_education)
    req_edu_rank = _education_rank(education_requirement)
    edu_ratio = 1.0 if cand_edu_rank >= req_edu_rank else max(0.4, cand_edu_rank / max(1, req_edu_rank))

    overall = (
        req_ratio * w["required_skill"]
        + pref_ratio * w["preferred_skill"]
        + text_sim * w["text_similarity"]
        + exp_ratio * w["experience"]
        + edu_ratio * w["education"]
    ) * 100.0

    matched_all = list(dict.fromkeys(matched_req + matched_pref))
    reasons = []
    if req_clean:
        reasons.append(f"Matched {len(matched_req)} of {len(req_clean)} required skills.")
    if pref_clean:
        reasons.append(f"Matched {len(matched_pref)} of {len(pref_clean)} preferred skills.")
    reasons.append(f"Profile-to-role text alignment is {round(text_sim * 100, 1)}%.")
    if missing_req:
        reasons.append(f"Developing {', '.join(missing_req[:4])} would strengthen compatibility.")

    return {
        "compatibility_score": round(min(100.0, max(0.0, overall)), 1),
        "required_skill_score": round(req_ratio * 100.0, 1),
        "preferred_skill_score": round(pref_ratio * 100.0, 1),
        "text_similarity_score": round(text_sim * 100.0, 1),
        "experience_score": round(exp_ratio * 100.0, 1),
        "education_score": round(edu_ratio * 100.0, 1),
        "matched_skills": matched_all,
        "missing_required_skills": missing_req,
        "missing_preferred_skills": missing_pref,
        "is_fallback": is_fallback,
        "explanation": {
            "weights_used": {k: round(v * 100, 1) for k, v in w.items()},
            "reasons": reasons,
            "disclaimer": "Compatibility score reflects alignment with listed role criteria and is not a guarantee of employment.",
        },
    }
