from rest_framework import status, views
from rest_framework.response import Response

from apps.jobs.models import JobRole
from apps.permissions.drf_permissions import HasCareerScopePermission
from apps.recommendations.models import CareerRecommendation
from apps.recommendations.services import (
    compute_skill_gap_for_role,
    generate_recommendations_for_candidate,
)


class CareerRecommendationView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "recommendations.view"

    def get(self, request):
        recs = CareerRecommendation.objects.filter(
            candidate=request.user, job_role__isnull=False
        ).select_related("job_role")
        if not recs.exists():
            recs = generate_recommendations_for_candidate(request.user)
        return Response(
            [
                {
                    "id": r.id,
                    "role_id": r.job_role_id,
                    "role_title": r.job_role.title,
                    "category": r.job_role.category,
                    "cluster_label": r.job_role.cluster_label,
                    "compatibility_score": r.compatibility_score,
                    "breakdown": {
                        "required_skill_score": r.required_skill_score,
                        "preferred_skill_score": r.preferred_skill_score,
                        "text_similarity_score": r.text_similarity_score,
                        "experience_score": r.experience_score,
                        "education_score": r.education_score,
                    },
                    "matched_skills": r.matched_skills_json,
                    "missing_required_skills": r.missing_required_skills_json,
                    "missing_preferred_skills": r.missing_preferred_skills_json,
                    "explanation": r.explanation_json,
                    "is_fallback": r.is_fallback,
                    "generated_at": r.generated_at,
                }
                for r in recs[:15]
            ]
        )

    def post(self, request):
        generate_recommendations_for_candidate(request.user)
        return self.get(request)


class SkillGapAnalysisView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "recommendations.view"

    def get(self, request):
        role_id = request.query_params.get("role_id")
        if role_id:
            role = JobRole.objects.filter(pk=role_id).first()
        else:
            top_rec = CareerRecommendation.objects.filter(
                candidate=request.user, job_role__isnull=False
            ).select_related("job_role").first()
            role = top_rec.job_role if top_rec else JobRole.objects.first()

        if not role:
            return Response({"detail": "No job role found for skill gap analysis."}, status=404)

        gap = compute_skill_gap_for_role(request.user, role)
        return Response(
            {
                "id": gap.id,
                "target_role": {
                    "id": role.id,
                    "title": role.title,
                    "category": role.category,
                    "description": role.description,
                },
                "existing_skills": gap.existing_skills_json,
                "missing_required_skills": gap.missing_required_skills_json,
                "missing_optional_skills": gap.missing_optional_skills_json,
                "high_demand_missing": gap.high_demand_missing_json,
                "readiness_percentage": gap.readiness_percentage,
                "generated_at": gap.generated_at,
            }
        )
