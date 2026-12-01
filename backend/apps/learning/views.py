from django.utils import timezone
from rest_framework import status, views
from rest_framework.response import Response

from apps.jobs.models import JobRole
from apps.learning.models import CandidateProgress, LearningPath, LearningResource
from apps.permissions.drf_permissions import HasCareerScopePermission
from apps.recommendations.services import compute_skill_gap_for_role
from apps.skills.models import Skill


class LearningPathView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "learning.manage"

    def _build_or_fetch_path(self, user, role: JobRole):
        gap = compute_skill_gap_for_role(user, role)
        missing_names = gap.missing_required_skills_json + [
            s for s in gap.missing_optional_skills_json if s not in gap.missing_required_skills_json
        ]
        skills = list(
            Skill.objects.filter(name__in=missing_names).order_by("-market_demand_score")
        )
        progress_map = {
            cp.skill_id: cp
            for cp in CandidateProgress.objects.filter(candidate=user, skill__in=skills)
        }

        steps = []
        total_hours = 0
        for idx, sk in enumerate(skills, start=1):
            resources = list(LearningResource.objects.filter(skill=sk, is_active=True))
            est_hours = sum(r.estimated_hours for r in resources[:2]) if resources else 16
            total_hours += est_hours
            importance = (
                "Required Core Skill"
                if sk.name in gap.missing_required_skills_json
                else "Recommended Differentiator"
            )
            cp = progress_map.get(sk.id)
            if not cp:
                cp = CandidateProgress.objects.create(candidate=user, skill=sk, status="not_started")

            steps.append(
                {
                    "sequence": idx,
                    "skill_id": sk.id,
                    "skill_name": sk.name,
                    "importance": importance,
                    "market_demand_score": sk.market_demand_score,
                    "estimated_hours": est_hours,
                    "duration_note": f"~{est_hours} estimated hours (self-paced estimate, not a guarantee)",
                    "status": cp.status,
                    "progress_percent": cp.progress_percent,
                    "resources": [
                        {
                            "id": r.id,
                            "title": r.title,
                            "provider": r.provider,
                            "resource_type": r.resource_type,
                            "difficulty_level": r.difficulty_level,
                            "estimated_hours": r.estimated_hours,
                            "url": r.url,
                            "project_suggestion": r.project_suggestion,
                        }
                        for r in resources
                    ],
                }
            )

        path, _ = LearningPath.objects.update_or_create(
            candidate=user,
            target_job_role=role,
            defaults={
                "title": f"{role.title} Skill-Up Roadmap",
                "steps_json": steps,
                "total_estimated_hours": total_hours,
            },
        )
        return path, steps

    def get(self, request):
        role_id = request.query_params.get("role_id")
        role = JobRole.objects.filter(pk=role_id).first() if role_id else JobRole.objects.first()
        if not role:
            return Response({"paths": [], "active_path": None})

        path, steps = self._build_or_fetch_path(request.user, role)
        return Response(
            {
                "id": path.id,
                "title": path.title,
                "target_role_id": role.id,
                "target_role_title": role.title,
                "total_estimated_hours": path.total_estimated_hours,
                "duration_disclaimer": "Learning durations are estimates based on average curriculum hours, not guarantees.",
                "steps": steps,
            }
        )


class CandidateProgressUpdateView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    required_permission = "learning.manage"

    def post(self, request):
        skill_id = request.data.get("skill_id")
        new_status = request.data.get("status")
        if new_status not in ("not_started", "currently_learning", "completed"):
            return Response({"detail": "Invalid status."}, status=400)
        skill = Skill.objects.filter(pk=skill_id).first()
        if not skill:
            return Response({"detail": "Skill not found."}, status=404)

        pct_map = {"not_started": 0, "currently_learning": 50, "completed": 100}
        now = timezone.now()
        cp, _ = CandidateProgress.objects.get_or_create(candidate=request.user, skill=skill)
        cp.status = new_status
        cp.progress_percent = int(request.data.get("progress_percent", pct_map[new_status]))
        if new_status == "currently_learning" and not cp.started_at:
            cp.started_at = now
        if new_status == "completed":
            cp.completed_at = now
            cp.progress_percent = 100
        cp.save()
        return Response(
            {
                "skill_id": skill.id,
                "skill_name": skill.name,
                "status": cp.status,
                "progress_percent": cp.progress_percent,
            }
        )
