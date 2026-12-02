"""Consent-enforced QuerySet helpers for candidate profile isolation."""
from django.db import models


class CandidateProfileQuerySet(models.QuerySet):
    def active_users(self):
        return self.select_related("user", "institution").filter(user__is_active=True)

    def recruiter_searchable(self):
        return self.active_users().filter(recruiter_search_consent=True)

    def public_resumes(self):
        return self.active_users().filter(resume_public_consent=True)

    def for_institution(self, institution_id: int):
        return self.active_users().filter(institution_id=institution_id)
