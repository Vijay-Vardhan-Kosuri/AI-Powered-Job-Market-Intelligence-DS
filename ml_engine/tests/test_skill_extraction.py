"""Unit tests for skill extraction, compound phrase matching, and co-occurrence mining."""
from ml_engine.skill_extraction.cooccurrence import compute_skill_cooccurrence
from ml_engine.skill_extraction.extractor import extract_skills_from_text
from ml_engine.skill_extraction.phrase_matcher import match_compound_phrases, summarize_skills_by_category


def test_boundary_skill_extraction():
    catalog = [
        {"id": 1, "name": "C++", "category": "Programming Languages", "aliases": ["cpp"]},
        {"id": 2, "name": "Power BI", "category": "Data Analytics", "aliases": ["powerbi"]},
        {"id": 3, "name": "Go", "category": "Programming Languages", "aliases": ["golang"]},
    ]
    extracted = extract_skills_from_text("Built services in C++ and dashboards in PowerBI, not Google.", catalog)
    names = {e["skill_name"] for e in extracted}
    assert "C++" in names
    assert "Power BI" in names
    assert "Go" not in names

    grouped = summarize_skills_by_category(extracted)
    assert "Data Analytics" in grouped


def test_phrase_matcher_and_cooccurrence():
    hits = match_compound_phrases("Built CI/CD and Power BI pipelines", ["Power BI", "Tableau"])
    assert hits == ["Power BI"]

    pairs = compute_skill_cooccurrence([["Python", "SQL", "Power BI"], ["Python", "SQL"]])
    assert pairs[0]["skill_a"] == "Python"
    assert pairs[0]["skill_b"] == "SQL"
    assert pairs[0]["cooccurrence_count"] == 2
