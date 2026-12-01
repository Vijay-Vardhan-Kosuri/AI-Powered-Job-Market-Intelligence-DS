"""K-Means clustering for job descriptions and skill profiles with explainable labels."""
from typing import Any, Dict, List
import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer

from ml_engine.preprocessing.text_cleaner import normalize_for_nlp


def cluster_job_market_profiles(
    items: List[Dict[str, Any]],
    n_clusters: int = 5,
) -> List[Dict[str, Any]]:
    """
    Cluster job descriptions / skill profiles into interpretable themes.
    Each item: {"title": str, "text": str, "skills": list[str]}
    """
    if not items:
        return []

    effective_k = max(1, min(n_clusters, len(items)))
    corpus = [
        normalize_for_nlp(f"{item.get('title', '')} {item.get('text', '')} {' '.join(item.get('skills', []))}")
        for item in items
    ]

    if effective_k == 1:
        top_skills = _top_items([s for it in items for s in it.get("skills", [])], 6)
        sample_roles = _top_items([it.get("title", "") for it in items], 4)
        return [
            {
                "cluster_id": 0,
                "cluster_label": " & ".join(top_skills[:2]) or "Core Technology Roles",
                "top_skills": top_skills,
                "sample_roles": sample_roles,
                "size_count": len(items),
                "summary_text": f"Unified cluster of {len(items)} roles centered on {', '.join(top_skills[:4])}.",
            }
        ]

    vectorizer = TfidfVectorizer(max_features=1200, ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(corpus)
    kmeans = KMeans(n_clusters=effective_k, random_state=42, n_init=10)
    labels = kmeans.fit_predict(tfidf_matrix)

    feature_names = np.array(vectorizer.get_feature_names_out())
    results: List[Dict[str, Any]] = []

    for cid in range(effective_k):
        member_indices = [idx for idx, lbl in enumerate(labels) if lbl == cid]
        if not member_indices:
            continue
        member_items = [items[idx] for idx in member_indices]
        centroid = kmeans.cluster_centers_[cid]
        top_term_idx = centroid.argsort()[::-1][:6]
        top_terms = [str(feature_names[i]).title() for i in top_term_idx]

        skill_list = [s for it in member_items for s in it.get("skills", [])]
        top_skills = _top_items(skill_list, 6) or top_terms[:5]
        sample_roles = _top_items([it.get("title", "") for it in member_items], 4)

        label_head = " / ".join(top_skills[:2]) if len(top_skills) >= 2 else (top_skills[0] if top_skills else f"Track {cid + 1}")
        cluster_label = f"{label_head} Track"

        results.append(
            {
                "cluster_id": int(cid),
                "cluster_label": cluster_label,
                "top_skills": top_skills,
                "sample_roles": sample_roles,
                "size_count": len(member_items),
                "summary_text": (
                    f"{cluster_label} groups {len(member_items)} market profiles emphasizing "
                    f"{', '.join(top_skills[:4])}."
                ),
            }
        )

    results.sort(key=lambda x: x["size_count"], reverse=True)
    return results


def _top_items(values: List[str], limit: int) -> List[str]:
    counts: Dict[str, int] = {}
    for val in values:
        v = (val or "").strip()
        if v:
            counts[v] = counts.get(v, 0) + 1
    return [k for k, _ in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]]
