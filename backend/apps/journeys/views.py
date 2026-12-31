from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.routing import match_v2v_peers, plan_journey_and_rescue
from apps.vehicles.views import _get_scoped_vehicle

from .models import Journey


class JourneyPlanView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        vehicle = _get_scoped_vehicle(request.user, request.data.get("vehicle_id"))
        source = str(request.data.get("source", "Dharmapuri"))
        destination = str(request.data.get("destination", "Bengaluru"))
        distance_km = float(request.data.get("distance_km", 138.0))
        start_soc = float(request.data.get("start_soc_pct", vehicle.current_soc_pct))
        reserve_soc = float(request.data.get("reserve_soc_pct", 15.0))

        plan = plan_journey_and_rescue(
            source=source,
            destination=destination,
            distance_km=distance_km,
            start_soc_pct=start_soc,
            battery_capacity_kwh=vehicle.battery_capacity_kwh,
            consumption_kwh_per_km=vehicle.baseline_efficiency_kwh_per_km,
            reserve_soc_pct=reserve_soc,
        )
        journey = Journey.objects.create(
            vehicle=vehicle,
            source=source,
            destination=destination,
            distance_km=plan["distance_km"],
            predicted_energy_kwh=plan["predicted_energy_kwh"],
            start_soc_pct=plan["start_soc_pct"],
            estimated_arrival_soc_pct=plan["estimated_arrival_soc_pct"],
            rescue_triggered=plan["rescue_triggered"],
            charging_stops_json=plan["charging_stops"],
            route_summary_json={"corridor_stations": plan["corridor_stations"]},
        )
        return Response({"id": str(journey.id), "vehicle_id": str(vehicle.id), **plan})


class JourneyHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, vehicle_id):
        vehicle = _get_scoped_vehicle(request.user, vehicle_id)
        items = vehicle.journeys.all()[:15]
        return Response(
            [
                {
                    "id": str(j.id),
                    "source": j.source,
                    "destination": j.destination,
                    "distance_km": j.distance_km,
                    "predicted_energy_kwh": j.predicted_energy_kwh,
                    "start_soc_pct": j.start_soc_pct,
                    "estimated_arrival_soc_pct": j.estimated_arrival_soc_pct,
                    "rescue_triggered": j.rescue_triggered,
                    "charging_stops": j.charging_stops_json,
                    "created_at": j.created_at,
                }
                for j in items
            ]
        )


class V2VMatchView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        vehicle = _get_scoped_vehicle(request.user, request.data.get("vehicle_id"))
        needed = float(request.data.get("needed_kwh", 5.0))
        return Response(match_v2v_peers(vehicle.current_soc_pct, needed))
