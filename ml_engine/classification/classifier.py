"""Supervised resume role classification using TF-IDF + scikit-learn."""
from pathlib import Path
from typing import Any, Dict, List, Tuple

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier

from ml_engine.evaluation.metrics import evaluate_classification
from ml_engine.preprocessing.text_cleaner import normalize_for_nlp


ALGORITHM_MAP = {
    "logistic_regression": lambda: LogisticRegression(max_iter=1000, random_state=42),
    "random_forest": lambda: RandomForestClassifier(n_estimators=150, random_state=42),
    "multinomial_nb": lambda: MultinomialNB(alpha=0.5),
}

FALLBACK_ROLE_KEYWORDS = {
    "Data Analyst": ["sql", "excel", "power bi", "tableau", "data analysis", "dashboard", "eda"],
    "Data Scientist": ["machine learning", "statistics", "pandas", "scikit-learn", "modeling", "python"],
    "Software Developer": ["java", "c++", "algorithms", "data structures", "oop", "spring", "backend"],
    "Web Developer": ["react", "javascript", "html", "css", "node.js", "tailwind", "frontend"],
    "Business Analyst": ["requirements", "stakeholder", "business analysis", "excel", "kpi", "jira"],
    "Machine Learning Engineer": ["tensorflow", "pytorch", "mlops", "deep learning", "nlp", "deployment"],
    "Cloud Engineer": ["aws", "azure", "docker", "kubernetes", "terraform", "ci/cd", "linux"],
    "Cybersecurity Analyst": ["siem", "vulnerability", "network security", "penetration", "soc", "firewall"],
}


def train_resume_classifier(
    texts: List[str],
    labels: List[str],
    algorithm: str = "logistic_regression",
    test_size: float = 0.2,
    artifact_path: Path = None,
) -> Dict[str, Any]:
    if len(texts) < 10 or len(set(labels)) < 2:
        raise ValueError("Insufficient training samples or distinct role classes for training.")

    cleaned = [normalize_for_nlp(t) for t in texts]
    num_classes = len(set(labels))
    expected_test_n = int(len(labels) * test_size) if isinstance(test_size, float) else int(test_size)
    can_stratify = (
        min(labels.count(c) for c in set(labels)) >= 2
        and expected_test_n >= num_classes
    )
    stratify = labels if can_stratify else None
    X_train, X_test, y_train, y_test = train_test_split(
        cleaned, labels, test_size=test_size, random_state=42, stratify=stratify
    )

    estimator_factory = ALGORITHM_MAP.get(algorithm, ALGORITHM_MAP["logistic_regression"])
    pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=4000)),
            ("clf", estimator_factory()),
        ]
    )
    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    distinct_labels = sorted(list(set(labels)))
    metrics = evaluate_classification(y_test, y_pred, distinct_labels)

    if artifact_path is not None:
        artifact_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(pipeline, artifact_path)

    return {
        "algorithm": algorithm,
        "train_size": len(X_train),
        "test_size": len(X_test),
        "classes": distinct_labels,
        **metrics,
        "artifact_path": str(artifact_path) if artifact_path else "",
    }


def predict_resume_role(text: str, artifact_path: Path = None) -> Tuple[str, float, str]:
    """Return (predicted_role, confidence, method)."""
    normalized = normalize_for_nlp(text)
    if artifact_path and Path(artifact_path).exists():
        try:
            pipeline = joblib.load(artifact_path)
            pred = pipeline.predict([normalized])[0]
            if hasattr(pipeline, "predict_proba"):
                probs = pipeline.predict_proba([normalized])[0]
                conf = float(max(probs))
            else:
                conf = 0.78
            return str(pred), round(conf, 4), "ml_classifier"
        except Exception:
            pass

    # Deterministic keyword fallback when trained artifact is unavailable
    text_lower = (text or "").lower()
    best_role = "Software Developer"
    best_hits = 0
    for role, kws in FALLBACK_ROLE_KEYWORDS.items():
        hits = sum(1 for kw in kws if kw in text_lower)
        if hits > best_hits:
            best_hits = hits
            best_role = role
    confidence = min(0.92, 0.45 + best_hits * 0.08)
    return best_role, round(confidence, 4), "keyword_fallback"
