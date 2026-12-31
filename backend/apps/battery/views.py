from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.digital_twin import simulate_five_year_soh
from ai_engine.predictors import predict_battery_health
from apps.vehicles.views import _get_scoped_vehicle

from .models import BatteryReport


class BatteryPredictView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        vehicle_id = request.data.get("vehicle_id")
        vehicle = _get_scoped_vehicle(request.user, vehicle_id)
        latest = vehicle.sensor_readings.first()

        age_years = float(request.data.get("age_years", max(0.3, 2026 - vehicle.manufacture_year)))
        cycles = int(request.data.get("charge_cycles", vehicle.charge_cycles))
        avg_temp = float(request.data.get("avg_temp_c", latest.battery_temp_c if latest else 30.0))
        fc_ratio = float(request.data.get("fast_charge_ratio", vehicle.fast_charge_ratio))

        pred = predict_battery_health(age_years, cycles, avg_temp, fc_ratio)
        twin = simulate_five_year_soh(
            initial_soh_pct=pred["predicted_soh_pct"],
            avg_temp_c=avg_temp,
            fast_charge_level="HIGH" if fc_ratio > 0.6 else ("MEDIUM" if fc_ratio > 0.3 else "LOW"),
        )
        report = BatteryReport.objects.create(
            vehicle=vehicle,
            predicted_soh_pct=pred["predicted_soh_pct"],
            temp_risk_level=pred["temp_risk_level"],
            degradation_rate_per_yr=twin["annual_degradation_pct"],
            estimated_remaining_years=twin["estimated_years_to_70_soh"],
            five_year_forecast_json=twin["curve"],
            recommendations_json=twin["self_recovery_advice"],
            model_version=pred["model_version"],
        )
        return Response(
            {
                "id": str(report.id),
                "vehicle_id": str(vehicle.id),
                **pred,
                "degradation_rate_per_yr": twin["annual_degradation_pct"],
                "estimated_years_to_70_soh": twin["estimated_years_to_70_soh"],
                "five_year_forecast": twin["curve"],
                "recommendations": twin["self_recovery_advice"],
                "disclaimer": "Prototype ML estimate based on synthetic training data.",
            },
            status=status.HTTP_200_OK,
        )


class BatteryReportHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, vehicle_id):
        vehicle = _get_scoped_vehicle(request.user, vehicle_id)
        reports = vehicle.battery_reports.all()[:15]
        return Response(
            [
                {
                    "id": str(r.id),
                    "predicted_soh_pct": r.predicted_soh_pct,
                    "temp_risk_level": r.temp_risk_level,
                    "degradation_rate_per_yr": r.degradation_rate_per_yr,
                    "estimated_remaining_years": r.estimated_remaining_years,
                    "five_year_forecast": r.five_year_forecast_json,
                    "recommendations": r.recommendations_json,
                    "model_version": r.model_version,
                    "created_at": r.created_at,
                }
                for r in reports
            ]
        )


class BatteryDigitalTwinView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        vehicle_id = request.data.get("vehicle_id")
        initial_soh = 95.0
        if vehicle_id:
            vehicle = _get_scoped_vehicle(request.user, vehicle_id)
            initial_soh = vehicle.current_soh_pct

        sim = simulate_five_year_soh(
            initial_soh_pct=float(request.data.get("initial_soh_pct", initial_soh)),
            daily_km=float(request.data.get("daily_km", 55.0)),
            avg_temp_c=float(request.data.get("avg_temp_c", 29.0)),
            fast_charge_level=str(request.data.get("fast_charge_level", "LOW")),
            driving_style=str(request.data.get("driving_style", "NORMAL")),
            charging_frequency=str(request.data.get("charging_frequency", "NORMAL")),
        )
        baseline_friendly = simulate_five_year_soh(
            initial_soh_pct=float(request.data.get("initial_soh_pct", initial_soh)),
            daily_km=45.0,
            avg_temp_c=25.0,
            fast_charge_level="LOW",
            driving_style="ECO",
            charging_frequency="NORMAL",
        )
        high_stress = simulate_five_year_soh(
            initial_soh_pct=float(request.data.get("initial_soh_pct", initial_soh)),
            daily_km=120.0,
            avg_temp_c=40.0,
            fast_charge_level="HIGH",
            driving_style="AGGRESSIVE",
            charging_frequency="FREQUENT",
        )
        return Response(
            {
                "selected_scenario": sim,
                "comparison": {
                    "battery_friendly": baseline_friendly,
                    "high_stress": high_stress,
                },
                "disclaimer": "Prototype Digital Twin simulation for educational and planning demonstration.",
            }
        )
