from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.predictors import predict_fault
from apps.vehicles.views import _get_scoped_vehicle

from .models import MaintenanceReport


class MaintenancePredictView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        vehicle = _get_scoped_vehicle(request.user, request.data.get("vehicle_id"))
        latest = vehicle.sensor_readings.first()
        prev = list(vehicle.sensor_readings.all()[:5])
        temp_rate = 0.2
        if len(prev) >= 2:
            temp_rate = round((prev[0].battery_temp_c - prev[-1].battery_temp_c) / max(1, len(prev) - 1), 3)

        b_temp = float(request.data.get("battery_temp_c", latest.battery_temp_c if latest else 30.0))
        volt = float(request.data.get("voltage_v", latest.voltage_v if latest else vehicle.nominal_voltage_v))
        curr = float(request.data.get("current_a", latest.current_a if latest else 40.0))
        m_temp = float(request.data.get("motor_temp_c", latest.motor_temp_c if latest else 48.0))
        t_rate = float(request.data.get("temp_change_rate", temp_rate))

        res = predict_fault(b_temp, volt, curr, m_temp, t_rate)
        report = MaintenanceReport.objects.create(
            vehicle=vehicle,
            fault_category=res["fault_category"],
            is_anomaly=res["is_anomaly"],
            anomaly_score=res["anomaly_score"],
            risk_score_0_100=res["risk_score_0_100"],
            primary_subsystem=res["primary_subsystem"],
            early_warning=res["early_warning"],
            recommendation=res["recommendation"],
            feature_importances_json=res["feature_importances"],
            model_version=res["model_version"],
        )
        return Response(
            {
                "id": str(report.id),
                "vehicle_id": str(vehicle.id),
                **res,
                "inputs": {
                    "battery_temp_c": b_temp,
                    "voltage_v": volt,
                    "current_a": curr,
                    "motor_temp_c": m_temp,
                    "temp_change_rate": t_rate,
                },
                "disclaimer": "Prototype anomaly/risk detection. Cannot certify real-world vehicle safety.",
            }
        )


class MaintenanceHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, vehicle_id):
        vehicle = _get_scoped_vehicle(request.user, vehicle_id)
        reports = vehicle.maintenance_reports.all()[:20]
        return Response(
            [
                {
                    "id": str(r.id),
                    "fault_category": r.fault_category,
                    "is_anomaly": r.is_anomaly,
                    "anomaly_score": r.anomaly_score,
                    "risk_score_0_100": r.risk_score_0_100,
                    "primary_subsystem": r.primary_subsystem,
                    "early_warning": r.early_warning,
                    "recommendation": r.recommendation,
                    "feature_importances": r.feature_importances_json,
                    "created_at": r.created_at,
                }
                for r in reports
            ]
        )
