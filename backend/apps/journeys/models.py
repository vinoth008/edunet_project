import uuid

from django.db import models

from apps.vehicles.models import Vehicle


class Journey(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.CASCADE, related_name="journeys"
    )
    source = models.CharField(max_length=120)
    destination = models.CharField(max_length=120)
    distance_km = models.FloatField()
    predicted_energy_kwh = models.FloatField()
    start_soc_pct = models.FloatField()
    estimated_arrival_soc_pct = models.FloatField()
    rescue_triggered = models.BooleanField(default=False)
    charging_stops_json = models.JSONField(default=list)
    route_summary_json = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
