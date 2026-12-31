import uuid

from django.db import models

from apps.vehicles.models import Vehicle


class BatteryReport(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.CASCADE, related_name="battery_reports"
    )
    predicted_soh_pct = models.FloatField()
    temp_risk_level = models.CharField(max_length=16, default="LOW")
    degradation_rate_per_yr = models.FloatField(default=1.8)
    estimated_remaining_years = models.FloatField(default=8.0)
    five_year_forecast_json = models.JSONField(default=list)
    recommendations_json = models.JSONField(default=list)
    model_version = models.CharField(max_length=40, default="rf-v1")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
