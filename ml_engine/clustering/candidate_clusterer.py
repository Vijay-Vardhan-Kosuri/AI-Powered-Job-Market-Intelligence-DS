"""Cluster candidate skill profiles into interpretable talent cohorts."""
from typing import Dict, List
from ml_engine.clustering.clusterer import cluster_job_market_profiles


def cluster_candidate_profiles(candidates: List[Dict], n_clusters: int = 4) -> List[Dict]:
    """
    candidates: [{"name": str, "target_role": str, "skills": list[str]}]
    """
    adapted = [
        {
            "title": c.get("target_role") or c.get("name", "Candidate"),
            "text": f"{c.get('target_role', '')} {' '.join(c.get('skills', []))}",
            "skills": c.get("skills", []),
        }
        for c in candidates
    ]
    return cluster_job_market_profiles(adapted, n_clusters=n_clusters)
