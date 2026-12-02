"""Stratified K-Fold cross-validation for resume role classifiers."""
from typing import Dict, List
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from ml_engine.preprocessing.text_cleaner import normalize_for_nlp


def run_stratified_cv(texts: List[str], labels: List[str], n_splits: int = 3) -> Dict[str, object]:
    cleaned = [normalize_for_nlp(t) for t in texts]
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=3000)),
        ("clf", LogisticRegression(max_iter=1000, random_state=42)),
    ])
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
    scores = cross_validate(pipeline, cleaned, labels, cv=cv, scoring=["accuracy", "f1_weighted"])
    return {
        "n_splits": n_splits,
        "mean_accuracy": round(float(np.mean(scores["test_accuracy"])), 4),
        "std_accuracy": round(float(np.std(scores["test_accuracy"])), 4),
        "mean_f1_weighted": round(float(np.mean(scores["test_f1_weighted"])), 4),
        "std_f1_weighted": round(float(np.std(scores["test_f1_weighted"])), 4),
        "fold_accuracies": [round(float(v), 4) for v in scores["test_accuracy"]],
    }
