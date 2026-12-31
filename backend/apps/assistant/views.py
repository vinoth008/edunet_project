"""Grounded tool-calling AI EV Assistant (works 100% offline with zero API key)."""
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.optimizer import recommend_charging_plan
from ai_engine.predictors import predict_battery_health, predict_fault, predict_range
from apps.vehicles.views import _get_scoped_vehicle


class AssistantChatView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        message = str(request.data.get("message", "")).strip()
        vehicle_id = request.data.get("vehicle_id")
        if not message:
            return Response({"reply": "Please ask a question about your EV battery, range, charging, or health."})

        vehicle = _get_scoped_vehicle(request.user, vehicle_id)
        latest = vehicle.sensor_readings.first()
        soc = latest.soc_pct if latest else vehicle.current_soc_pct
        b_temp = latest.battery_temp_c if latest else 30.0
        m_temp = latest.motor_temp_c if latest else 46.0
        volt = latest.voltage_v if latest else vehicle.nominal_voltage_v
        curr = latest.current_a if latest else 35.0
        cons = latest.energy_consumption_kwh_km if latest else vehicle.baseline_efficiency_kwh_per_km

        q = message.lower()
        snapshot = {}
        if any(k in q for k in ["health", "soh", "degrad", "battery life"]):
            res = predict_battery_health(max(0.3, 2026 - vehicle.manufacture_year), vehicle.charge_cycles, b_temp, vehicle.fast_charge_ratio)
            snapshot = res
            reply = (
                f"For **{vehicle.name}**, the prototype ML model estimates battery health (SOH) at "
                f"**{res['predicted_soh_pct']}%** with **{res['temp_risk_level']}** thermal risk "
                f"(current pack temp: {b_temp}°C, {vehicle.charge_cycles} cycles). "
                "Keep daily SOC between 20% and 80% and limit DC fast charging to preserve longevity."
            )
            intent = "BATTERY_HEALTH"
        elif any(k in q for k in ["range", "far", "km", "distance"]):
            res = predict_range(soc, vehicle.battery_capacity_kwh, 55.0, 28.0, max(0.10, cons))
            snapshot = res
            reply = (
                f"At **{soc:.1f}% SOC**, **{vehicle.name}** has an estimated remaining range of "
                f"**{res['estimated_range_km']} km** (assuming {cons:.2f} kWh/km). "
                "Smooth acceleration and keeping highway speeds steady around 65–75 km/h will maximize range."
            )
            intent = "RANGE_PREDICTION"
        elif any(k in q for k in ["charg", "cost", "tariff", "when"]):
            res = recommend_charging_plan(soc, vehicle.battery_capacity_kwh, 80.0, vehicle.baseline_efficiency_kwh_per_km)
            snapshot = res
            best = res["best_window"]
            reply = (
                f"I recommend charging **{vehicle.name}** from **{soc:.1f}%** to **{res['recommended_target_soc_pct']}%** "
                f"during **{best['window']} ({best['label']})**. Estimated energy: **{res['energy_required_kwh']} kWh**, "
                f"time: **{res['estimated_duration_hours']} hrs** (at 7.4 kW), cost: **₹{best['estimated_cost']}** "
                f"(saving ~₹{res['estimated_savings_vs_peak']} vs peak)."
            )
            intent = "CHARGING_ADVICE"
        elif any(k in q for k in ["temp", "heat", "fault", "alert", "mainten", "motor", "risk"]):
            res = predict_fault(b_temp, volt, curr, m_temp)
            snapshot = res
            reply = (
                f"Current diagnostic status for **{vehicle.name}** is **{res['fault_category']}** "
                f"(risk score: **{res['risk_score_0_100']}/100**, battery: {b_temp}°C, motor: {m_temp}°C, voltage: {volt}V). "
                f"{res['recommendation']}"
            )
            intent = "DIAGNOSTICS"
        else:
            bat = predict_battery_health(max(0.3, 2026 - vehicle.manufacture_year), vehicle.charge_cycles, b_temp, vehicle.fast_charge_ratio)
            rng = predict_range(soc, vehicle.battery_capacity_kwh, 55.0, 28.0, max(0.10, cons))
            flt = predict_fault(b_temp, volt, curr, m_temp)
            snapshot = {"soh_pct": bat["predicted_soh_pct"], "range_km": rng["estimated_range_km"], "status": flt["fault_category"]}
            reply = (
                f"Here is a live summary for **{vehicle.name}**: SOC **{soc:.1f}%**, estimated range **{rng['estimated_range_km']} km**, "
                f"predicted battery health **{bat['predicted_soh_pct']}%**, and diagnostic status **{flt['fault_category']}**. "
                "Ask me about battery health, remaining range, smart charging windows, or temperature alerts!"
            )
            intent = "GENERAL_SUMMARY"

        return Response(
            {
                "vehicle_id": str(vehicle.id),
                "intent": intent,
                "reply": reply,
                "grounded_snapshot": snapshot,
                "mode": "grounded-offline-engine",
            }
        )
