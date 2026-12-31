from rest_framework import serializers

from .models import Alert, SensorReading, Vehicle


class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = [
            "id",
            "owner",
            "name",
            "manufacturer",
            "model",
            "registration_no",
            "battery_capacity_kwh",
            "nominal_voltage_v",
            "baseline_efficiency_kwh_per_km",
            "current_soc_pct",
            "current_soh_pct",
            "odometer_km",
            "charge_cycles",
            "manufacture_year",
            "fast_charge_ratio",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "created_at", "updated_at"]

    def validate_battery_capacity_kwh(self, value):
        if not (5.0 <= value <= 250.0):
            raise serializers.ValidationError("Battery capacity must be between 5 and 250 kWh.")
        return value

    def validate_current_soc_pct(self, value):
        if not (0.0 <= value <= 100.0):
            raise serializers.ValidationError("SOC must be between 0 and 100%.")
        return value

    def validate_current_soh_pct(self, value):
        if not (0.0 <= value <= 100.0):
            raise serializers.ValidationError("SOH must be between 0 and 100%.")
        return value


class SensorReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SensorReading
        fields = [
            "id",
            "vehicle",
            "timestamp",
            "soc_pct",
            "soh_pct",
            "voltage_v",
            "current_a",
            "battery_temp_c",
            "motor_temp_c",
            "speed_kmh",
            "acceleration_ms2",
            "energy_consumption_kwh_km",
            "ambient_temp_c",
            "scenario_tag",
        ]
        read_only_fields = ["id", "vehicle", "timestamp"]


class AlertSerializer(serializers.ModelSerializer):
    vehicle_name = serializers.CharField(source="vehicle.name", read_only=True)

    class Meta:
        model = Alert
        fields = [
            "id",
            "vehicle",
            "vehicle_name",
            "alert_type",
            "severity",
            "title",
            "message",
            "is_read",
            "created_at",
        ]
        read_only_fields = ["id", "vehicle", "vehicle_name", "alert_type", "severity", "title", "message", "created_at"]
