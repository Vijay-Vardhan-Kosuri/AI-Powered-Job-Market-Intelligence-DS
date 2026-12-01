from django.conf import settings
from django.utils import timezone
from rest_framework import status, views
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.jobs.models import Job
from apps.market_intelligence.models import JobMarketDataset
from apps.ml_management.models import MLModel, ModelTrainingHistory
from apps.permissions.drf_permissions import HasCareerScopePermission
from ml_engine.classification.classifier import train_resume_classifier


class MLModelManagementView(views.APIView):
    permission_classes = [HasCareerScopePermission]
    permission_map = {
        "GET": "ml.models.view",
        "POST": "ml.models.train",
    }

    def get(self, request):
        models = MLModel.objects.select_related("trained_by").all()
        history = ModelTrainingHistory.objects.select_related("ml_model", "triggered_by").all()[:30]
        return Response(
            {
                "models": [
                    {
                        "id": m.id,
                        "name": m.name,
                        "model_type": m.model_type,
                        "version": m.version,
                        "algorithm": m.algorithm,
                        "status": m.status,
                        "accuracy": m.accuracy,
                        "precision_score": m.precision_score,
                        "recall_score": m.recall_score,
                        "f1_score": m.f1_score,
                        "metrics": m.metrics_json,
                        "is_active": m.is_active,
                        "trained_by": m.trained_by.email if m.trained_by else "System",
                        "created_at": m.created_at,
                    }
                    for m in models
                ],
                "training_history": [
                    {
                        "id": h.id,
                        "model_name": h.ml_model.name,
                        "model_version": h.ml_model.version,
                        "algorithm": h.ml_model.algorithm,
                        "triggered_by": h.triggered_by.email if h.triggered_by else "System",
                        "parameters": h.parameters_json,
                        "train_size": h.train_size,
                        "test_size": h.test_size,
                        "accuracy": h.accuracy,
                        "precision_score": h.precision_score,
                        "recall_score": h.recall_score,
                        "f1_score": h.f1_score,
                        "confusion_matrix": h.confusion_matrix_json,
                        "status": h.status,
                        "notes": h.notes,
                        "started_at": h.started_at,
                        "completed_at": h.completed_at,
                    }
                    for h in history
                ],
            }
        )

    def post(self, request):
        """Train and evaluate the Resume Classifier on a held-out test split."""
        algorithm = request.data.get("algorithm", "logistic_regression")
        test_size = float(request.data.get("test_size", 0.25))
        test_size = max(0.15, min(0.4, test_size))

        # Build labeled training corpus using Job categories (core career tracks)
        texts = []
        labels = []
        for job in Job.objects.select_related("job_role").prefetch_related("required_skills__skill").all():
            role_label = job.category or (job.job_role.category if job.job_role else "Software Engineering")
            skills_txt = " ".join(rs.skill.name for rs in job.required_skills.all())
            texts.append(f"{job.title} {job.description} {job.requirements_text} {skills_txt}")
            labels.append(role_label)

        # Keep role classes with at least 2 samples for stratified split
        label_counts = {}
        for lbl in labels:
            label_counts[lbl] = label_counts.get(lbl, 0) + 1
        filtered = [(t, l) for t, l in zip(texts, labels) if label_counts[l] >= 2]
        if len(filtered) < 10:
            return Response(
                {"detail": "At least 10 labeled samples across >=2 classes are required for evaluation."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        f_texts, f_labels = zip(*filtered)
        version_num = MLModel.objects.filter(model_type="resume_classifier").count() + 1
        version = f"v1.{version_num}"
        artifact_path = settings.ML_ARTIFACTS_DIR / f"resume_classifier_{version}.joblib"

        result = train_resume_classifier(
            list(f_texts),
            list(f_labels),
            algorithm=algorithm,
            test_size=test_size,
            artifact_path=artifact_path,
        )

        # Deactivate previous active resume classifiers
        MLModel.objects.filter(model_type="resume_classifier", is_active=True).update(
            is_active=False, status="archived"
        )
        ml_model = MLModel.objects.create(
            name="Resume Role Classifier",
            model_type="resume_classifier",
            version=version,
            algorithm=algorithm,
            artifact_path=str(artifact_path),
            status="active",
            accuracy=result["accuracy"],
            precision_score=result["precision"],
            recall_score=result["recall"],
            f1_score=result["f1_score"],
            metrics_json={"classes": result["classes"], "test_size": result["test_size"]},
            is_active=True,
            trained_by=request.user,
        )
        dataset = JobMarketDataset.objects.filter(status="active").first()
        history = ModelTrainingHistory.objects.create(
            ml_model=ml_model,
            dataset=dataset,
            triggered_by=request.user,
            parameters_json={"algorithm": algorithm, "test_size": test_size},
            train_size=result["train_size"],
            test_size=result["test_size"],
            accuracy=result["accuracy"],
            precision_score=result["precision"],
            recall_score=result["recall"],
            f1_score=result["f1_score"],
            confusion_matrix_json=result["confusion_matrix"],
            status="completed",
            notes=f"Evaluated on {result['test_size']} held-out samples across {len(result['classes'])} classes.",
            completed_at=timezone.now(),
        )
        log_audit_event(
            actor=request.user,
            action="ML_MODEL_TRAINED",
            resource_type="MLModel",
            resource_id=ml_model.id,
            request=request,
            details={"version": version, "algorithm": algorithm, "accuracy": result["accuracy"]},
        )
        return Response(
            {
                "model_id": ml_model.id,
                "history_id": history.id,
                "version": version,
                "algorithm": algorithm,
                "accuracy": result["accuracy"],
                "precision": result["precision"],
                "recall": result["recall"],
                "f1_score": result["f1_score"],
                "train_size": result["train_size"],
                "test_size": result["test_size"],
                "confusion_matrix": result["confusion_matrix"],
            },
            status=status.HTTP_201_CREATED,
        )
