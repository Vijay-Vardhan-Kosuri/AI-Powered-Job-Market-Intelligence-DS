from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.market_intelligence.models import JobMarketDataset


class MLModel(models.Model):
    MODEL_TYPES = [
        ("resume_classifier", "Resume Role Classifier"),
        ("job_clustering", "Job & Skill Clustering"),
        ("recommender", "Career Recommendation Engine"),
    ]
    STATUS_CHOICES = [
        ("active", "Active"),
        ("archived", "Archived"),
        ("training", "Training"),
        ("failed", "Failed"),
    ]

    name = models.CharField(max_length=140)
    model_type = models.CharField(max_length=40, choices=MODEL_TYPES, db_index=True)
    version = models.CharField(max_length=40)
    algorithm = models.CharField(max_length=120)
    artifact_path = models.CharField(max_length=255, blank=True, default="")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="active")
    accuracy = models.FloatField(null=True, blank=True)
    precision_score = models.FloatField(null=True, blank=True)
    recall_score = models.FloatField(null=True, blank=True)
    f1_score = models.FloatField(null=True, blank=True)
    metrics_json = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    trained_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "ml_models"
        ordering = ["-created_at"]


class ModelTrainingHistory(models.Model):
    STATUS_CHOICES = [
        ("completed", "Completed"),
        ("running", "Running"),
        ("failed", "Failed"),
    ]

    ml_model = models.ForeignKey(
        MLModel, on_delete=models.CASCADE, related_name="training_runs"
    )
    dataset = models.ForeignKey(
        JobMarketDataset, on_delete=models.SET_NULL, null=True, blank=True
    )
    triggered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    parameters_json = models.JSONField(default=dict, blank=True)
    train_size = models.PositiveIntegerField(default=0)
    test_size = models.PositiveIntegerField(default=0)
    accuracy = models.FloatField(null=True, blank=True)
    precision_score = models.FloatField(null=True, blank=True)
    recall_score = models.FloatField(null=True, blank=True)
    f1_score = models.FloatField(null=True, blank=True)
    confusion_matrix_json = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="completed")
    notes = models.TextField(blank=True, default="")
    started_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "model_training_history"
        ordering = ["-started_at"]
