"""Unit tests for resume parsing, contact extraction, quality, education, and PII redaction."""
from ml_engine.preprocessing.pii_redactor import redact_pii
from ml_engine.resume_parser.bullet_analyzer import analyze_resume_bullets
from ml_engine.resume_parser.comparator import compare_resume_snapshots
from ml_engine.resume_parser.contact_extractor import extract_contact_metadata
from ml_engine.resume_parser.education_normalizer import normalize_education_entries
from ml_engine.resume_parser.quality_scorer import score_resume_structure


def test_contact_and_pii_redaction():
    sample = "Contact aarav@example.com or +91-9876543210 https://github.com/aarav"
    meta = extract_contact_metadata(sample)
    assert meta["emails"] == ["aarav@example.com"]
    assert len(meta["github"]) == 1
    redacted = redact_pii(sample)
    assert "aarav@example.com" not in redacted
    assert "[EMAIL_REDACTED]" in redacted


def test_quality_education_bullets_and_comparator():
    edu = normalize_education_entries(["B.Tech in Computer Science (CGPA: 8.7/10)"])
    assert edu["highest_degree"] == "Bachelor's Degree"
    assert edu["cgpa"] == 8.7

    bullets = analyze_resume_bullets(["Built ETL pipeline reducing latency by 35%", "Assisted team"])
    assert bullets["action_verb_count"] == 1
    assert bullets["quantified_count"] == 1

    quality = score_resume_structure(
        {"education": ["B.Tech"], "experience": ["Intern"], "projects": ["ML App"], "certifications": []},
        [{"skill_name": "Python"}, {"skill_name": "SQL"}],
    )
    assert 60 <= quality["structural_score"] <= 80

    diff = compare_resume_snapshots(["Python", "SQL"], ["Python", "SQL", "Power BI"])
    assert diff["added_skills"] == ["Power BI"]
