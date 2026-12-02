"""Evaluate K-Means clustering quality using Silhouette Score and Inertia."""
from typing import Dict, List, Optional
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import silhouette_score
from ml_engine.preprocessing.text_cleaner import normalize_for_nlp


def evaluate_k_range(texts: List[str], k_min: int = 2, k_max: int = 6) -> List[Dict]:
    if len(texts) < 3:
        return []
    cleaned = [normalize_for_nlp(t) for t in texts]
    matrix = TfidfVectorizer(max_features=1000).fit_transform(cleaned)
    upper = min(k_max, len(texts) - 1)
    results = []
    for k in range(max(2, k_min), upper + 1):
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = km.fit_predict(matrix)
        sil = float(silhouette_score(matrix, labels)) if len(set(labels)) > 1 else 0.0
        results.append({"k": k, "silhouette_score": round(sil, 4), "inertia": round(float(km.inertia_), 2)})
    return results


def recommend_optimal_k(texts: List[str], k_min: int = 2, k_max: int = 6) -> Optional[int]:
    evaluated = evaluate_k_range(texts, k_min=k_min, k_max=k_max)
    if not evaluated:
        return None
    best = max(evaluated, key=lambda row: row["silhouette_score"])
    return int(best["k"])
