"""Reusable QuerySet helpers for approved, active job postings."""
from django.db import models


class ActiveJobQuerySet(models.QuerySet):
    def approved_active(self):
        return self.filter(status="approved", is_active=True)

    def by_category(self, category: str):
        return self.approved_active().filter(category__iexact=category)

    def remote_friendly(self):
        return self.approved_active().filter(work_mode__in=["remote", "hybrid"])

    def within_experience(self, years: float):
        return self.approved_active().filter(experience_min__lte=years)


def get_active_jobs_queryset(model_cls):
    return ActiveJobQuerySet(model_cls, using=model_cls._default_manager.db).approved_active()
