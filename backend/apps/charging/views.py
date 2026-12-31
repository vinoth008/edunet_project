from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.optimizer import recommend_charging_plan
from apps.vehicles.views import _get_scoped_vehicle

from .models import ChargingSession


class ChargingRecommendView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        vehicle_id = request.data.get("vehicle_id")
        vehicle = _get_scoped_vehicle(request.user, vehicle_id)
        plan = recommend_charging_plan(
            current_soc_pct=float(request.data.get("current_soc_pct", vehicle.current_soc_pct)),
            battery_capacity_kwh=float(request.data.get("battery_capacity_kwh", vehicle.battery_capacity_kwh)),
            next_journey_km=float(request.data.get("next_journey_km", 80.0)),
            efficiency_kwh_per_km=float(vehicle.baseline_efficiency_kwh_per_km),
            charger_power_kw=float(request.data.get("charger_power_kw", 7.4)),
            base_tariff_per_kwh=float(request.data.get("tariff_per_kwh", 8.0)),
        )
        return Response({"vehicle_id": str(vehicle.id), **plan})


class ChargingSessionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        vehicle = _get_scoped_vehicle(request.user, request.data.get("vehicle_id"))
        start_soc = float(request.data.get("start_soc_pct", vehicle.current_soc_pct))
        target_soc = float(request.data.get("target_soc_pct", 80.0))
        charger_kw = float(request.data.get("charger_power_kw", 7.4))
        tariff = float(request.data.get("tariff_per_kwh", 8.0))
        energy = round(max(0.0, vehicle.battery_capacity_kwh * ((target_soc - start_soc) / 100.0) / 0.90), 2)
        duration = round(energy / max(1.0, charger_kw), 2)
        cost = round(energy * tariff, 2)

        session = ChargingSession.objects.create(
            vehicle=vehicle,
            start_time=timezone.now(),
            start_soc_pct=start_soc,
            target_soc_pct=target_soc,
            charger_power_kw=charger_kw,
            energy_delivered_kwh=energy,
            tariff_per_kwh=tariff,
            estimated_cost=cost,
            duration_hours=duration,
            status=str(request.data.get("status", "PLANNED")).upper(),
        )
        return Response(
            {
                "id": str(session.id),
                "vehicle_id": str(vehicle.id),
                "start_soc_pct": session.start_soc_pct,
                "target_soc_pct": session.target_soc_pct,
                "charger_power_kw": session.charger_power_kw,
                "energy_delivered_kwh": session.energy_delivered_kwh,
                "estimated_cost": session.estimated_cost,
                "duration_hours": session.duration_hours,
                "status": session.status,
                "created_at": session.created_at,
            },
            status=status.HTTP_201_CREATED,
        )


class ChargingSessionListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, vehicle_id):
        vehicle = _get_scoped_vehicle(request.user, vehicle_id)
        sessions = vehicle.charging_sessions.all()[:20]
        return Response(
            [
                {
                    "id": str(s.id),
                    "start_soc_pct": s.start_soc_pct,
                    "target_soc_pct": s.target_soc_pct,
                    "charger_power_kw": s.charger_power_kw,
                    "energy_delivered_kwh": s.energy_delivered_kwh,
                    "tariff_per_kwh": s.tariff_per_kwh,
                    "estimated_cost": s.estimated_cost,
                    "duration_hours": s.duration_hours,
                    "status": s.status,
                    "created_at": s.created_at,
                }
                for s in sessions
            ]
        )
