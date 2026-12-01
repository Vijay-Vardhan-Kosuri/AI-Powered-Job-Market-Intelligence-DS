from django.utils.text import slugify
from rest_framework import status, views
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.permissions.services import user_has_permission
from apps.skills.models import Skill, SkillCategory


class SkillTaxonomyView(views.APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return super().get_permissions()

    def get(self, request):
        category_slug = request.query_params.get("category")
        search = (request.query_params.get("search") or "").strip()
        categories = SkillCategory.objects.all()
        skills_qs = Skill.objects.select_related("category").filter(is_active=True)
        if category_slug:
            skills_qs = skills_qs.filter(category__slug=category_slug)
        if search:
            skills_qs = skills_qs.filter(name__icontains=search)

        return Response(
            {
                "categories": [
                    {
                        "id": c.id,
                        "name": c.name,
                        "slug": c.slug,
                        "description": c.description,
                    }
                    for c in categories
                ],
                "skills": [
                    {
                        "id": s.id,
                        "name": s.name,
                        "slug": s.slug,
                        "category_id": s.category_id,
                        "category_name": s.category.name,
                        "aliases": s.aliases_json,
                        "market_demand_score": s.market_demand_score,
                    }
                    for s in skills_qs
                ],
            }
        )

    def post(self, request):
        if not user_has_permission(request.user, "skills.manage"):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        name = (request.data.get("name") or "").strip()
        category_id = request.data.get("category_id")
        if not name or not category_id:
            return Response({"detail": "name and category_id are required."}, status=400)
        cat = SkillCategory.objects.filter(pk=category_id).first()
        if not cat:
            return Response({"detail": "Skill category not found."}, status=404)
        slug = slugify(name)[:140]
        if Skill.objects.filter(slug=slug).exists():
            return Response({"detail": "Skill already exists."}, status=400)

        skill = Skill.objects.create(
            name=name,
            slug=slug,
            category=cat,
            aliases_json=request.data.get("aliases", []),
            description=request.data.get("description", ""),
            market_demand_score=float(request.data.get("market_demand_score", 60.0)),
        )
        log_audit_event(
            actor=request.user,
            action="SKILL_CREATED",
            resource_type="Skill",
            resource_id=skill.id,
            request=request,
            status_code=201,
        )
        return Response(
            {"id": skill.id, "name": skill.name, "category_name": cat.name},
            status=status.HTTP_201_CREATED,
        )

    def delete(self, request, pk=None):
        if not user_has_permission(request.user, "skills.manage"):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        skill = Skill.objects.filter(pk=pk).first()
        if not skill:
            return Response({"detail": "Skill not found."}, status=404)
        skill.is_active = False
        skill.save(update_fields=["is_active"])
        return Response(status=status.HTTP_204_NO_CONTENT)
