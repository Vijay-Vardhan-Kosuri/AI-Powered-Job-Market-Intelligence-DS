from django.db import models
from django.utils import timezone


class SkillCategory(models.Model):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True, default="")
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = "skill_categories"
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name


class Skill(models.Model):
    name = models.CharField(max_length=120, unique=True, db_index=True)
    slug = models.SlugField(max_length=140, unique=True)
    category = models.ForeignKey(
        SkillCategory, on_delete=models.PROTECT, related_name="skills"
    )
    aliases_json = models.JSONField(default=list, blank=True)
    description = models.TextField(blank=True, default="")
    market_demand_score = models.FloatField(default=50.0)
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "skills"
        ordering = ["name"]

    def __str__(self):
        return self.name
