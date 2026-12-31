from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.predictors import predict_battery_health, predict_fault, predict_range
from simulator.scenarios import SCENARIOS, generate_reading_payload

from .models import Alert, SensorReading, Vehicle
from .serializers import AlertSerializer, SensorReadingSerializer, VehicleSerializer


def _get_scoped_vehicle(user, vehicle_id):
    qs = Vehicle.objects.all() if user.role in ("ADMIN", "SERVICE_CENTRE") else Vehicle.objects.filter(owner=user)
    return get_object_or_404(qs, pk=vehicle_id)


class VehicleViewSet(viewsets.ModelViewSet):
    serializer_class = VehicleSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ("ADMIN", "SERVICE_CENTRE"):
            return Vehicle.objects.all().select_related("owner")
        return Vehicle.objects.filter(owner=user)

    def perform_create(self, serializer):
        vehicle = serializer.save(owner=self.request.user)
        payload = generate_reading_payload(vehicle, "NORMAL")
        SensorReading.objects.create(vehicle=vehicle, **payload)

    @action(detail=True, methods=["get"])
    def dashboard(self, request, pk=None):
        vehicle = self.get_object()
        latest = vehicle.sensor_readings.first()
        recent = list(vehicle.sensor_readings.all()[:20])
        recent.reverse()

        soc = latest.soc_pct if latest else vehicle.current_soc_pct
        b_temp = latest.battery_temp_c if latest else 30.0
        m_temp = latest.motor_temp_c if latest else 45.0
        speed = latest.speed_kmh if latest else 50.0
        cons = latest.energy_consumption_kwh_km if latest else vehicle.baseline_efficiency_kwh_per_km
        volt = latest.voltage_v if latest else vehicle.nominal_voltage_v
        curr = latest.current_a if latest else 35.0
        amb = latest.ambient_temp_c if latest else 28.0

        range_res = predict_range(soc, vehicle.battery_capacity_kwh, max(25.0, speed), amb, max(0.10, cons))
        fault_res = predict_fault(b_temp, volt, curr, m_temp)
        age_years = max(0.2, 2026 - vehicle.manufacture_year)
        bat_res = predict_battery_health(age_years, vehicle.charge_cycles, b_temp, vehicle.fast_charge_ratio)

        # AI Intelligence Score (0-100)
        ai_score = round(
            max(
                20.0,
                min(
                    100.0,
                    bat_res["predicted_soh_pct"] * 0.45
                    + (100.0 - fault_res["risk_score_0_100"]) * 0.35
                    + min(100.0, soc) * 0.20,
                ),
            ),
            1,
        )

        unread_alerts = Alert.objects.filter(vehicle=vehicle, is_read=False).count()
        return Response(
            {
                "vehicle": VehicleSerializer(vehicle).data,
                "kpis": {
                    "soc_pct": round(soc, 1),
                    "soh_pct": bat_res["predicted_soh_pct"],
                    "estimated_range_km": range_res["estimated_range_km"],
                    "energy_consumption_kwh_km": round(cons, 3),
                    "ai_intelligence_score": ai_score,
                    "vehicle_status": fault_res["fault_category"],
                    "risk_score": fault_res["risk_score_0_100"],
                    "unread_alerts": unread_alerts,
                },
                "latest_reading": SensorReadingSerializer(latest).data if latest else None,
                "history": SensorReadingSerializer(recent, many=True).data,
                "prototype_note": "Simulated telemetry & synthetic ML prototype estimates.",
            }
        )

    @action(detail=True, methods=["get", "post"])
    def sensors(self, request, pk=None):
        vehicle = self.get_object()
        if request.method == "POST":
            serializer = SensorReadingSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            reading = serializer.save(vehicle=vehicle)
            vehicle.current_soc_pct = reading.soc_pct
            vehicle.current_soh_pct = reading.soh_pct
            vehicle.save(update_fields=["current_soc_pct", "current_soh_pct", "updated_at"])
            return Response(SensorReadingSerializer(reading).data, status=status.HTTP_201_CREATED)
        limit = min(200, int(request.query_params.get("limit", 40)))
        qs = vehicle.sensor_readings.all()[:limit]
        return Response(SensorReadingSerializer(qs, many=True).data)

    @action(detail=True, methods=["post"])
    def simulate(self, request, pk=None):
        vehicle = self.get_object()
        scenario = str(request.data.get("scenario", "NORMAL")).upper()
        count = max(1, min(20, int(request.data.get("count", 3))))
        if scenario not in SCENARIOS:
            return Response(
                {"detail": f"Unknown scenario. Choose from: {', '.join(SCENARIOS.keys())}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        created = []
        alerts_created = []
        for _ in range(count):
            payload = generate_reading_payload(vehicle, scenario)
            reading = SensorReading.objects.create(vehicle=vehicle, **payload)
            vehicle.current_soc_pct = reading.soc_pct
            created.append(reading)

        vehicle.save(update_fields=["current_soc_pct", "updated_at"])
        latest = created[-1]
        fault_res = predict_fault(
            latest.battery_temp_c, latest.voltage_v, latest.current_a, latest.motor_temp_c
        )

        if fault_res["fault_category"] in ("WARNING", "CRITICAL") or scenario != "NORMAL":
            alert_type = Alert.AlertType.MAINTENANCE
            if "HEAT" in scenario or latest.battery_temp_c >= 45:
                alert_type = Alert.AlertType.OVERHEAT
            elif "MOTOR" in scenario:
                alert_type = Alert.AlertType.MOTOR
            elif "VOLTAGE" in scenario:
                alert_type = Alert.AlertType.VOLTAGE
            alert = Alert.objects.create(
                vehicle=vehicle,
                user=vehicle.owner,
                alert_type=alert_type,
                severity=Alert.Severity.CRITICAL if fault_res["fault_category"] == "CRITICAL" else Alert.Severity.WARNING,
                title=f"{scenario.replace('_', ' ').title()} detected on {vehicle.name}",
                message=fault_res["recommendation"],
            )
            alerts_created.append(AlertSerializer(alert).data)

        return Response(
            {
                "scenario": scenario,
                "readings_created": len(created),
                "latest_reading": SensorReadingSerializer(latest).data,
                "fault_assessment": fault_res,
                "alerts_created": alerts_created,
            },
            status=status.HTTP_201_CREATED,
        )


class AlertListView(generics.ListAPIView):
    serializer_class = AlertSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ("ADMIN", "SERVICE_CENTRE"):
            return Alert.objects.all().select_related("vehicle")
        return Alert.objects.filter(user=user).select_related("vehicle")


class AlertMarkReadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        qs = Alert.objects.all() if request.user.role == "ADMIN" else Alert.objects.filter(user=request.user)
        alert = get_object_or_404(qs, pk=pk)
        alert.is_read = True
        alert.save(update_fields=["is_read"])
        return Response(AlertSerializer(alert).data)
