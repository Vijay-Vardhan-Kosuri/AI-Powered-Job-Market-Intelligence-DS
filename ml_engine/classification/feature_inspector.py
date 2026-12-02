"""Inspect top discriminating TF-IDF n-grams per predicted career category."""
from typing import Dict, List
import numpy as np


def extract_top_role_features(pipeline, top_n: int = 8) -> Dict[str, List[str]]:
    tfidf = pipeline.named_steps.get("tfidf")
    clf = pipeline.named_steps.get("clf")
    if tfidf is None or clf is None or not hasattr(clf, "coef_"):
        return {}

    feature_names = np.array(tfidf.get_feature_names_out())
    classes = list(clf.classes_)
    coef = clf.coef_
    results: Dict[str, List[str]] = {}

    for idx, cls_name in enumerate(classes):
        weights = coef[idx] if coef.shape[0] > 1 else coef[0]
        top_idx = np.argsort(weights)[::-1][:top_n]
        results[str(cls_name)] = [str(feature_names[i]) for i in top_idx]
    return results
