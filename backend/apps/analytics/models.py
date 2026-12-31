import uuid

from django.db import models

from apps.vehicles.models import Vehicle


class DriverAnalysis(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.CASCADE, related_name="driver_analyses"
    )
    category = models.CharField(max_length=20)
    efficiency_score_0_100 = models.FloatField()
    cluster_id = models.IntegerField(default=0)
    avg_acceleration = models.FloatField(default=1.2)
    hard_braking_count = models.PositiveIntegerField(default=1)
    speed_variance = models.FloatField(default=8.0)
    energy_consumption_kwh_km = models.FloatField(default=0.16)
    recommendation = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class SustainabilityReport(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.CASCADE, related_name="sustainability_reports"
    )
    period_label = models.CharField(max_length=40, default="Monthly")
    distance_km = models.FloatField()
    electricity_kwh = models.FloatField()
    grid_factor_kg_per_kwh = models.FloatField()
    ev_co2_kg = models.FloatField()
    ice_baseline_co2_kg = models.FloatField()
    co2_saved_kg = models.FloatField()
    impact_score_0_100 = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class AIRecommendation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.CASCADE, related_name="ai_recommendations"
    )
    rec_type = models.CharField(max_length=24)
    title = models.CharField(max_length=160)
    message = models.TextField()
    metadata_json = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
