"""Service layer connecting resume uploads to ML parsing, skill extraction, and classification."""
from django.conf import settings
from django.db import transaction

from apps.candidates.models import CandidateSkill, StudentProfile
from apps.ml_management.models import MLModel
from apps.resumes.models import ExtractedSkill, Resume, ResumeAnalysis
from apps.skills.models import Skill
from ml_engine.classification.classifier import predict_resume_role
from ml_engine.preprocessing.text_cleaner import clean_text
from ml_engine.resume_parser.extractor import extract_resume_text, parse_resume_sections
from ml_engine.skill_extraction.extractor import extract_skills_from_text


def build_skill_catalog():
    return [
        {
            "id": s.id,
            "name": s.name,
            "category": s.category.name,
            "aliases": s.aliases_json or [],
        }
        for s in Skill.objects.select_related("category").filter(is_active=True)
    ]


@transaction.atomic
def analyze_resume_text_and_persist(resume: Resume, raw_text: str) -> ResumeAnalysis:
    cleaned = clean_text(raw_text)
    resume.raw_text = raw_text
    resume.cleaned_text = cleaned
    resume.save(update_fields=["raw_text", "cleaned_text"])

    sections = parse_resume_sections(cleaned)
    catalog = build_skill_catalog()
    extracted = extract_skills_from_text(cleaned, catalog)

    active_clf = MLModel.objects.filter(
        model_type="resume_classifier", is_active=True, status="active"
    ).first()
    artifact_path = (
        active_clf.artifact_path
        if active_clf and active_clf.artifact_path
        else settings.ML_ARTIFACTS_DIR / "resume_classifier.joblib"
    )
    predicted_role, confidence, method = predict_resume_role(cleaned, artifact_path=artifact_path)

    analysis, _ = ResumeAnalysis.objects.update_or_create(
        resume=resume,
        defaults={
            "candidate": resume.candidate,
            "predicted_role": predicted_role,
            "confidence_score": confidence,
            "extracted_education_json": sections["education"],
            "extracted_certifications_json": sections["certifications"],
            "extracted_experience_json": sections["experience"],
            "extracted_projects_json": sections["projects"],
            "section_summary_json": {
                "classification_method": method,
                "estimated_experience_years": sections["estimated_experience_years"],
                "section_counts": sections["section_counts"],
            },
            "total_skills_found": len(extracted),
        },
    )

    ExtractedSkill.objects.filter(resume=resume).delete()
    profile, _ = StudentProfile.objects.get_or_create(user=resume.candidate)

    skill_objs = {s.id: s for s in Skill.objects.filter(id__in=[e["skill_id"] for e in extracted])}
    for item in extracted:
        skill_obj = skill_objs.get(item["skill_id"])
        if not skill_obj:
            continue
        ExtractedSkill.objects.create(
            resume=resume,
            resume_analysis=analysis,
            skill=skill_obj,
            raw_text_match=item["raw_text_match"],
            category_name=item["category_name"],
            extraction_method=item["extraction_method"],
            confidence=item["confidence"],
            is_confirmed_by_user=False,
        )
        # Do not infer proficiency from keyword occurrence alone (leave proficiency_level=None)
        CandidateSkill.objects.get_or_create(
            candidate=profile,
            skill=skill_obj,
            defaults={"source": "extracted", "proficiency_level": None},
        )

    if not profile.experience_years and sections["estimated_experience_years"]:
        profile.experience_years = sections["estimated_experience_years"]
    if not profile.target_role_name and predicted_role:
        profile.target_role_name = predicted_role
    profile.calculate_profile_completion()
    profile.save()

    return analysis


def process_uploaded_resume(user, uploaded_file) -> ResumeAnalysis:
    filename = uploaded_file.name
    file_bytes = uploaded_file.read()
    raw_text = extract_resume_text(filename, file_bytes)
    if not raw_text.strip():
        raise ValueError("Could not extract readable text from the uploaded resume file.")

    # Mark prior resumes non-primary
    Resume.objects.filter(candidate=user, is_primary=True).update(is_primary=False)
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "pdf"
    uploaded_file.seek(0)

    resume = Resume.objects.create(
        candidate=user,
        file=uploaded_file,
        original_filename=filename,
        file_type=ext,
        file_size_bytes=len(file_bytes),
        is_primary=True,
        is_active=True,
    )
    return analyze_resume_text_and_persist(resume, raw_text)
