"""Unit tests for ML cross-validation, model comparator, feature inspector, and clustering."""
from ml_engine.classification.classifier import train_resume_classifier
from ml_engine.classification.feature_inspector import extract_top_role_features
from ml_engine.clustering.candidate_clusterer import cluster_candidate_profiles
from ml_engine.clustering.evaluator import recommend_optimal_k
from ml_engine.evaluation.cross_validator import run_stratified_cv
from ml_engine.evaluation.model_comparator import compare_classifiers


CORPUS_TEXTS = [
    "python sql power bi excel data analysis dashboard statistics",
    "sql tableau power bi reporting data visualization kpi",
    "excel sql business metrics dashboard analytics",
    "python sql exploratory data analysis pandas power bi",
    "react javascript typescript html css tailwind frontend web",
    "javascript react next.js css web ui components",
    "node.js react typescript rest api web development",
    "html css javascript react frontend responsive design",
    "aws docker kubernetes terraform linux cloud devops ci cd",
    "docker kubernetes aws terraform infrastructure automation",
    "linux bash aws cloud security docker ci cd",
    "terraform aws kubernetes cloud deployment pipelines",
]
CORPUS_LABELS = [
    "Data Analyst", "Data Analyst", "Data Analyst", "Data Analyst",
    "Web Developer", "Web Developer", "Web Developer", "Web Developer",
    "Cloud Engineer", "Cloud Engineer", "Cloud Engineer", "Cloud Engineer",
]


def test_cv_comparator_and_feature_inspector(tmp_path):
    cv_res = run_stratified_cv(CORPUS_TEXTS, CORPUS_LABELS, n_splits=2)
    assert cv_res["mean_accuracy"] >= 0.75

    bench = compare_classifiers(CORPUS_TEXTS, CORPUS_LABELS, algorithms=["logistic_regression", "multinomial_nb"], test_size=0.25)
    assert len(bench) == 2

    art = tmp_path / "clf.joblib"
    train_resume_classifier(CORPUS_TEXTS, CORPUS_LABELS, artifact_path=art)
    import joblib
    pipe = joblib.load(art)
    top_feats = extract_top_role_features(pipe, top_n=4)
    assert "Data Analyst" in top_feats


def test_clustering_silhouette_and_candidate_cohorts():
    k = recommend_optimal_k(CORPUS_TEXTS, k_min=2, k_max=4)
    assert k in (2, 3, 4)

    cohorts = cluster_candidate_profiles([
        {"name": "A", "target_role": "Data Analyst", "skills": ["Python", "SQL", "Power BI"]},
        {"name": "B", "target_role": "Web Developer", "skills": ["React", "JavaScript", "CSS3"]},
        {"name": "C", "target_role": "Data Scientist", "skills": ["Python", "Pandas", "Scikit-learn"]},
    ], n_clusters=2)
    assert len(cohorts) == 2
