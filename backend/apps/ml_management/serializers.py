"""DRF serializers for MLModel and ModelTrainingHistory."""
from rest_framework import serializers
from apps.ml_management.models import MLModel, ModelTrainingHistory


class MLModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = MLModel
        fields = ["id", "name", "model_type", "version", "algorithm", "status", "accuracy", "precision_score", "recall_score", "f1_score", "is_active", "created_at"]


class ModelTrainingHistorySerializer(serializers.ModelSerializer):
    model_version = serializers.CharField(source="ml_model.version", read_only=True)

    class Meta:
        model = ModelTrainingHistory
        fields = ["id", "ml_model", "model_version", "train_size", "test_size", "accuracy", "f1_score", "status", "started_at", "completed_at"]
