"""Unit tests for what-if simulator, learning sequencer, salary IQR, forecaster, and CSV validator."""
import pandas as pd
from ml_engine.evaluation.dataset_validator import validate_market_dataframe
from ml_engine.recommendation.learning_sequencer import order_learning_skills
from ml_engine.recommendation.what_if_simulator import simulate_skill_uplift
from ml_engine.trend_analysis.forecaster import forecast_skill_demand_trend
from ml_engine.trend_analysis.salary_analyzer import analyze_salary_distribution


def test_what_if_and_learning_sequencer():
    sim = simulate_skill_uplift(
        current_skills=["Python", "SQL"],
        candidate_skills_to_learn=["Power BI"],
        required_skills=["Python", "SQL", "Power BI"],
        preferred_skills=["Statistics"],
        target_description="Data Analyst building BI dashboards",
    )
    assert sim["uplift_points"] > 0

    ordered = order_learning_skills(["Scikit-learn", "Python", "Pandas"], {"Python": 96, "Pandas": 90, "Scikit-learn": 89})
    assert ordered.index("Python") < ordered.index("Pandas") < ordered.index("Scikit-learn")


def test_salary_iqr_forecaster_and_validator():
    sal = analyze_salary_distribution([600000, 750000, 800000, 850000, 900000, 4500000])
    assert 4500000 in sal["outliers"]

    fc = forecast_skill_demand_trend([100, 120, 140, 160])
    assert fc["direction"] == "rising"
    assert fc["next_period_estimate"] >= 165

    df = pd.DataFrame([{"skill": "Python", "industry": "Tech", "location": "BLR", "period_month": "2026-10", "job_postings_count": 50}])
    assert validate_market_dataframe(df)["is_valid"] is True
