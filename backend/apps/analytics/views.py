from django.conf import settings
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.predictors import predict_driver_behavior
from ai_engine.registry import ModelRegistry
from ai_engine.sustainability import compute_sustainability_metrics
from apps.accounts.permissions import IsAdminOrServiceCentre
from apps.accounts.models import User
from apps.vehicles.models import Alert, Vehicle
from apps.vehicles.views import _get_scoped_vehicle

from .models import DriverAnalysis, SustainabilityReport


class DriverAnalyzeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        vehicle = _get_scoped_vehicle(request.user, request.data.get("vehicle_id"))
        avg_accel = float(request.data.get("avg_acceleration", 1.35))
        hard_brake = int(request.data.get("hard_braking_count", 2))
        speed_var = float(request.data.get("speed_variance", 10.5))
        cons = float(request.data.get("energy_consumption_kwh_km", vehicle.baseline_efficiency_kwh_per_km))

        res = predict_driver_behavior(avg_accel, hard_brake, speed_var, cons)
        analysis = DriverAnalysis.objects.create(
            vehicle=vehicle,
            category=res["category"],
            efficiency_score_0_100=res["efficiency_score_0_100"],
            cluster_id=res["cluster_id"],
            avg_acceleration=avg_accel,
            hard_braking_count=hard_brake,
            speed_variance=speed_var,
            energy_consumption_kwh_km=cons,
            recommendation=res["recommendation"],
        )
        return Response({"id": str(analysis.id), "vehicle_id": str(vehicle.id), **res})


class DriverHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, vehicle_id):
        vehicle = _get_scoped_vehicle(request.user, vehicle_id)
        items = vehicle.driver_analyses.all()[:15]
        return Response(
            [
                {
                    "id": str(i.id),
                    "category": i.category,
                    "efficiency_score_0_100": i.efficiency_score_0_100,
                    "cluster_id": i.cluster_id,
                    "avg_acceleration": i.avg_acceleration,
                    "hard_braking_count": i.hard_braking_count,
                    "speed_variance": i.speed_variance,
                    "energy_consumption_kwh_km": i.energy_consumption_kwh_km,
                    "recommendation": i.recommendation,
                    "created_at": i.created_at,
                }
                for i in items
            ]
        )


class SustainabilityView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, vehicle_id):
        vehicle = _get_scoped_vehicle(request.user, vehicle_id)
        distance_km = float(request.query_params.get("distance_km", max(1200.0, vehicle.odometer_km * 0.1)))
        electricity_kwh = float(
            request.query_params.get("electricity_kwh", distance_km * vehicle.baseline_efficiency_kwh_per_km)
        )
        metrics = compute_sustainability_metrics(
            distance_km=distance_km,
            electricity_kwh=electricity_kwh,
            grid_factor_kg_per_kwh=settings.GRID_EMISSION_FACTOR_KG_PER_KWH,
            ice_baseline_co2_kg_per_km=settings.ICE_BASELINE_CO2_KG_PER_KM,
        )
        SustainabilityReport.objects.create(
            vehicle=vehicle,
            period_label="Current Snapshot",
            distance_km=metrics["distance_km"],
            electricity_kwh=metrics["electricity_kwh"],
            grid_factor_kg_per_kwh=metrics["grid_factor_kg_per_kwh"],
            ev_co2_kg=metrics["ev_co2_kg"],
            ice_baseline_co2_kg=metrics["ice_baseline_co2_kg"],
            co2_saved_kg=metrics["co2_saved_kg"],
            impact_score_0_100=metrics["impact_score_0_100"],
        )
        return Response({"vehicle_id": str(vehicle.id), "vehicle_name": vehicle.name, **metrics})


class AdminOverviewView(APIView):
    permission_classes = [IsAdminOrServiceCentre]

    def get(self, request):
        return Response(
            {
                "total_users": User.objects.count(),
                "total_vehicles": Vehicle.objects.count(),
                "open_alerts": Alert.objects.filter(is_read=False).count(),
                "critical_alerts": Alert.objects.filter(severity=Alert.Severity.CRITICAL, is_read=False).count(),
                "ml_registry": ModelRegistry.status(),
                "ml_metrics": ModelRegistry.get_metrics(),
            }
        )
