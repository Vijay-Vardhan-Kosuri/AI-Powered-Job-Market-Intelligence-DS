"""DRF serializers for Institution, CounselorNote, and CounselingSession."""
from rest_framework import serializers
from apps.institutions.models import CounselingSession, CounselorNote, Institution


class InstitutionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Institution
        fields = ["id", "name", "code", "domain", "location", "website", "is_verified", "is_active"]


class CounselorNoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = CounselorNote
        fields = ["id", "student", "note_type", "title", "content", "recommendations_json", "created_at"]


class CounselingSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CounselingSession
        fields = ["id", "student", "topic", "scheduled_at", "status", "meeting_notes"]
