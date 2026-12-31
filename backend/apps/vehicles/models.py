import uuid

from django.conf import settings
from django.db import models


class Vehicle(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="vehicles"
    )
    name = models.CharField(max_length=120)
    manufacturer = models.CharField(max_length=80, default="Generic EV")
    model = models.CharField(max_length=120)
    registration_no = models.CharField(max_length=40, unique=True)
    battery_capacity_kwh = models.FloatField(default=60.0)
    nominal_voltage_v = models.FloatField(default=400.0)
    baseline_efficiency_kwh_per_km = models.FloatField(default=0.16)
    current_soc_pct = models.FloatField(default=80.0)
    current_soh_pct = models.FloatField(default=95.0)
    odometer_km = models.FloatField(default=12500.0)
    charge_cycles = models.PositiveIntegerField(default=180)
    manufacture_year = models.PositiveIntegerField(default=2024)
    fast_charge_ratio = models.FloatField(default=0.25)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.registration_no})"


class SensorReading(models.Model):
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.CASCADE, related_name="sensor_readings"
    )
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    soc_pct = models.FloatField()
    soh_pct = models.FloatField()
    voltage_v = models.FloatField()
    current_a = models.FloatField()
    battery_temp_c = models.FloatField()
    motor_temp_c = models.FloatField()
    speed_kmh = models.FloatField(default=0.0)
    acceleration_ms2 = models.FloatField(default=0.0)
    energy_consumption_kwh_km = models.FloatField(default=0.16)
    ambient_temp_c = models.FloatField(default=28.0)
    scenario_tag = models.CharField(max_length=40, default="NORMAL")

    class Meta:
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["vehicle", "-timestamp"]),
        ]


class Alert(models.Model):
    class AlertType(models.TextChoices):
        OVERHEAT = "OVERHEAT", "Overheating"
        VOLTAGE = "VOLTAGE", "Voltage Instability"
        LOW_RANGE = "LOW_RANGE", "Low Range"
        MAINTENANCE = "MAINTENANCE", "Predictive Maintenance"
        CHARGING = "CHARGING", "Charging Advisory"
        MOTOR = "MOTOR", "Motor Anomaly"

    class Severity(models.TextChoices):
        INFO = "INFO", "Info"
        WARNING = "WARNING", "Warning"
        CRITICAL = "CRITICAL", "Critical"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name="alerts")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="alerts"
    )
    alert_type = models.CharField(max_length=24, choices=AlertType.choices)
    severity = models.CharField(max_length=16, choices=Severity.choices, default=Severity.INFO)
    title = models.CharField(max_length=160)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "is_read", "-created_at"]),
        ]
