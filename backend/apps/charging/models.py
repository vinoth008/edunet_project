import uuid

from django.db import models

from apps.vehicles.models import Vehicle


class ChargingSession(models.Model):
    class Status(models.TextChoices):
        PLANNED = "PLANNED", "Planned"
        ACTIVE = "ACTIVE", "Active"
        COMPLETED = "COMPLETED", "Completed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.CASCADE, related_name="charging_sessions"
    )
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)
    start_soc_pct = models.FloatField()
    target_soc_pct = models.FloatField()
    charger_power_kw = models.FloatField(default=7.4)
    energy_delivered_kwh = models.FloatField(default=0.0)
    tariff_per_kwh = models.FloatField(default=8.0)
    estimated_cost = models.FloatField(default=0.0)
    duration_hours = models.FloatField(default=0.0)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PLANNED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
