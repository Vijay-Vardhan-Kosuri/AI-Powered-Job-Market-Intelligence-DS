"""Benchmark multiple classification algorithms on an identical held-out test split."""
from typing import Dict, List
from ml_engine.classification.classifier import ALGORITHM_MAP, train_resume_classifier


def compare_classifiers(
    texts: List[str],
    labels: List[str],
    algorithms: List[str] = None,
    test_size: float = 0.25,
) -> List[Dict]:
    algos = algorithms or list(ALGORITHM_MAP.keys())
    benchmarks = []
    for algo in algos:
        res = train_resume_classifier(texts, labels, algorithm=algo, test_size=test_size)
        benchmarks.append(
            {
                "algorithm": algo,
                "accuracy": res["accuracy"],
                "precision": res["precision"],
                "recall": res["recall"],
                "f1_score": res["f1_score"],
                "test_size": res["test_size"],
            }
        )
    benchmarks.sort(key=lambda r: r["f1_score"], reverse=True)
    return benchmarks
