"""Recommendation and skill-gap computation services."""
from django.db import transaction

from apps.candidates.models import StudentProfile
from apps.jobs.models import Job, JobRole
from apps.permissions.models import SystemConfiguration
from apps.recommendations.models import CareerRecommendation, SkillGapAnalysis
from apps.resumes.models import Resume
from ml_engine.recommendation.engine import DEFAULT_WEIGHTS, score_candidate_for_target


def get_recommendation_weights():
    weights = dict(DEFAULT_WEIGHTS)
    key_map = {
        "rec_weight_required_skill": "required_skill",
        "rec_weight_preferred_skill": "preferred_skill",
        "rec_weight_text_similarity": "text_similarity",
        "rec_weight_experience": "experience",
        "rec_weight_education": "education",
    }
    configs = SystemConfiguration.objects.filter(key__in=key_map.keys())
    for cfg in configs:
        try:
            weights[key_map[cfg.key]] = float(cfg.value)
        except (TypeError, ValueError):
            pass
    return weights


def get_candidate_context(user):
    profile, _ = StudentProfile.objects.get_or_create(user=user)
    cand_skills = list(profile.skills.select_related("skill").values_list("skill__name", flat=True))
    latest_resume = Resume.objects.filter(candidate=user, is_active=True).first()
    resume_text = latest_resume.cleaned_text if latest_resume else ""
    candidate_text = f"{profile.headline} {profile.bio} {resume_text}".strip()
    candidate_education = f"{profile.degree} {profile.field_of_study}".strip()
    return profile, cand_skills, candidate_text, candidate_education


@transaction.atomic
def generate_recommendations_for_candidate(user):
    profile, cand_skills, cand_text, cand_edu = get_candidate_context(user)
    weights = get_recommendation_weights()

    roles = JobRole.objects.prefetch_related("core_skills").all()
    CareerRecommendation.objects.filter(candidate=user, job_role__isnull=False, job__isnull=True).delete()

    created_recs = []
    for role in roles:
        core_skill_names = [s.name for s in role.core_skills.all()]
        # Split core skills into primary required (first 70%) and preferred (remaining)
        split_idx = max(1, int(round(len(core_skill_names) * 0.7))) if core_skill_names else 0
        req_skills = core_skill_names[:split_idx]
        pref_skills = core_skill_names[split_idx:]

        scored = score_candidate_for_target(
            candidate_skills=cand_skills,
            candidate_text=cand_text,
            candidate_experience_years=profile.experience_years,
            candidate_education=cand_edu,
            required_skills=req_skills,
            preferred_skills=pref_skills,
            target_description=f"{role.title} {role.category} {role.description}",
            experience_min=role.experience_min,
            experience_max=role.experience_max,
            education_requirement=role.typical_education,
            weights=weights,
        )
        rec = CareerRecommendation.objects.create(
            candidate=user,
            job_role=role,
            compatibility_score=scored["compatibility_score"],
            required_skill_score=scored["required_skill_score"],
            preferred_skill_score=scored["preferred_skill_score"],
            text_similarity_score=scored["text_similarity_score"],
            experience_score=scored["experience_score"],
            education_score=scored["education_score"],
            matched_skills_json=scored["matched_skills"],
            missing_required_skills_json=scored["missing_required_skills"],
            missing_preferred_skills_json=scored["missing_preferred_skills"],
            explanation_json=scored["explanation"],
            is_fallback=scored["is_fallback"],
        )
        created_recs.append(rec)

    created_recs.sort(key=lambda r: r.compatibility_score, reverse=True)
    if created_recs:
        top_role = created_recs[0].job_role
        compute_skill_gap_for_role(user, top_role)
    return created_recs


def score_candidate_for_job(user, job: Job):
    profile, cand_skills, cand_text, cand_edu = get_candidate_context(user)
    weights = get_recommendation_weights()
    req_skills = list(job.required_skills.select_related("skill").values_list("skill__name", flat=True))
    pref_skills = list(job.preferred_skills.select_related("skill").values_list("skill__name", flat=True))
    return score_candidate_for_target(
        candidate_skills=cand_skills,
        candidate_text=cand_text,
        candidate_experience_years=profile.experience_years,
        candidate_education=cand_edu,
        required_skills=req_skills,
        preferred_skills=pref_skills,
        target_description=f"{job.title} {job.category} {job.description} {job.requirements_text}",
        experience_min=job.experience_min,
        experience_max=job.experience_max,
        education_requirement=job.education_requirement,
        weights=weights,
    )


def compute_skill_gap_for_role(user, role: JobRole) -> SkillGapAnalysis:
    profile, cand_skills, _, _ = get_candidate_context(user)
    cand_lower = {s.lower() for s in cand_skills}
    role_skills = list(role.core_skills.all().order_by("-market_demand_score"))
    split_idx = max(1, int(round(len(role_skills) * 0.7))) if role_skills else 0
    req_skills = role_skills[:split_idx]
    opt_skills = role_skills[split_idx:]

    existing = [s.name for s in role_skills if s.name.lower() in cand_lower]
    missing_req = [s.name for s in req_skills if s.name.lower() not in cand_lower]
    missing_opt = [s.name for s in opt_skills if s.name.lower() not in cand_lower]
    high_demand_missing = [
        s.name for s in role_skills if s.name.lower() not in cand_lower and s.market_demand_score >= 70
    ]

    total = len(role_skills) or 1
    readiness_pct = round((len(existing) / total) * 100.0, 1)

    gap, _ = SkillGapAnalysis.objects.update_or_create(
        candidate=user,
        target_job_role=role,
        defaults={
            "existing_skills_json": existing,
            "missing_required_skills_json": missing_req,
            "missing_optional_skills_json": missing_opt,
            "high_demand_missing_json": high_demand_missing,
            "readiness_percentage": readiness_pct,
        },
    )
    return gap
