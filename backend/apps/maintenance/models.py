import uuid

from django.db import models

from apps.vehicles.models import Vehicle


class MaintenanceReport(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.CASCADE, related_name="maintenance_reports"
    )
    fault_category = models.CharField(max_length=16, default="NORMAL")
    is_anomaly = models.BooleanField(default=False)
    anomaly_score = models.FloatField(default=0.0)
    risk_score_0_100 = models.FloatField(default=10.0)
    primary_subsystem = models.CharField(max_length=24, default="NONE")
    early_warning = models.BooleanField(default=False)
    recommendation = models.TextField()
    feature_importances_json = models.JSONField(default=dict)
    model_version = models.CharField(max_length=40, default="rf-iso-v1")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
