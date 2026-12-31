"""Typed inference helpers backed by the trained Scikit-learn model registry."""
import pandas as pd

from .registry import ModelRegistry


def predict_battery_health(
    age_years: float,
    charge_cycles: int,
    avg_temp_c: float,
    fast_charge_ratio: float,
    avg_discharge_rate: float = 0.85,
) -> dict:
    artifact = ModelRegistry.get_artifact("battery_health")
    if artifact is not None:
        df = pd.DataFrame(
            [
                {
                    "age_years": age_years,
                    "charge_cycles": charge_cycles,
                    "avg_temp_c": avg_temp_c,
                    "fast_charge_ratio": fast_charge_ratio,
                    "avg_discharge_rate": avg_discharge_rate,
                }
            ]
        )
        soh = float(artifact["model"].predict(df)[0])
        version = artifact["version"]
    else:
        soh = 100.0 - (1.2 * age_years + 0.009 * charge_cycles + 0.18 * max(0.0, avg_temp_c - 25.0))
        version = "fallback-heuristic"
    soh = round(max(50.0, min(100.0, soh)), 2)

    if avg_temp_c >= 48:
        temp_risk = "CRITICAL"
    elif avg_temp_c >= 40:
        temp_risk = "HIGH"
    elif avg_temp_c >= 34:
        temp_risk = "MODERATE"
    else:
        temp_risk = "LOW"

    return {"predicted_soh_pct": soh, "temp_risk_level": temp_risk, "model_version": version}


def predict_range(
    soc_pct: float,
    capacity_kwh: float,
    avg_speed_kmh: float = 55.0,
    ambient_temp_c: float = 28.0,
    consumption_kwh_km: float = 0.16,
    road_factor: float = 1.0,
) -> dict:
    artifact = ModelRegistry.get_artifact("range_predictor")
    if artifact is not None:
        df = pd.DataFrame(
            [
                {
                    "soc_pct": soc_pct,
                    "capacity_kwh": capacity_kwh,
                    "avg_speed_kmh": avg_speed_kmh,
                    "ambient_temp_c": ambient_temp_c,
                    "consumption_kwh_km": consumption_kwh_km,
                    "road_factor": road_factor,
                }
            ]
        )
        km = float(artifact["model"].predict(df)[0])
        version = artifact["version"]
    else:
        km = (capacity_kwh * (soc_pct / 100.0)) / max(0.08, consumption_kwh_km)
        version = "fallback-heuristic"
    return {"estimated_range_km": round(max(0.0, km), 1), "model_version": version}


def predict_fault(
    battery_temp_c: float,
    voltage_v: float,
    current_a: float,
    motor_temp_c: float,
    temp_change_rate: float = 0.2,
) -> dict:
    artifact = ModelRegistry.get_artifact("fault_classifier")
    if artifact is not None:
        df = pd.DataFrame(
            [
                {
                    "battery_temp_c": battery_temp_c,
                    "voltage_v": voltage_v,
                    "current_a": current_a,
                    "motor_temp_c": motor_temp_c,
                    "temp_change_rate": temp_change_rate,
                }
            ]
        )
        category = str(artifact["model"].predict(df)[0])
        scaled = artifact["scaler"].transform(df)
        iso_pred = int(artifact["iso"].predict(scaled)[0])
        iso_score = float(artifact["iso"].decision_function(scaled)[0])
        importances = dict(
            zip(artifact["features"], [round(float(x), 4) for x in artifact["model"].feature_importances_])
        )
        version = artifact["version"]
    else:
        category = "CRITICAL" if battery_temp_c >= 50 or motor_temp_c >= 90 else ("WARNING" if battery_temp_c >= 39 else "NORMAL")
        iso_pred = -1 if category != "NORMAL" else 1
        iso_score = -0.15 if category != "NORMAL" else 0.12
        importances = {}
        version = "fallback-heuristic"

    is_anomaly = iso_pred == -1
    if category == "CRITICAL":
        risk_score = 88.0
        subsystem = "THERMAL" if battery_temp_c >= 50 else "MOTOR"
        rec = "Critical anomaly detected. Safely stop vehicle, inspect cooling/high-voltage system at a service centre."
    elif category == "WARNING" or is_anomaly:
        risk_score = 54.0
        subsystem = "ELECTRICAL" if abs(voltage_v - 400.0) > 25 else "THERMAL"
        rec = "Early warning trend detected. Reduce aggressive load and schedule a diagnostic inspection soon."
    else:
        risk_score = 12.0
        subsystem = "NONE"
        rec = "All monitored parameters are within normal prototype operating bounds."

    return {
        "fault_category": category,
        "is_anomaly": is_anomaly,
        "anomaly_score": round(iso_score, 4),
        "risk_score_0_100": risk_score,
        "primary_subsystem": subsystem,
        "early_warning": category == "WARNING" or (category == "NORMAL" and is_anomaly),
        "recommendation": rec,
        "feature_importances": importances,
        "model_version": version,
    }


def predict_driver_behavior(
    avg_acceleration: float,
    hard_braking_count: int,
    speed_variance: float,
    energy_consumption_kwh_km: float,
) -> dict:
    artifact = ModelRegistry.get_artifact("driver_classifier")
    if artifact is not None:
        df = pd.DataFrame(
            [
                {
                    "avg_acceleration": avg_acceleration,
                    "hard_braking_count": hard_braking_count,
                    "speed_variance": speed_variance,
                    "energy_consumption_kwh_km": energy_consumption_kwh_km,
                }
            ]
        )
        category = str(artifact["model"].predict(df)[0])
        cluster_id = int(artifact["kmeans"].predict(artifact["scaler"].transform(df))[0])
    else:
        category = "ECO" if energy_consumption_kwh_km < 0.16 else ("AGGRESSIVE" if energy_consumption_kwh_km > 0.21 else "NORMAL")
        cluster_id = 0

    raw_score = 100.0 - (avg_acceleration * 10.0 + hard_braking_count * 2.5 + speed_variance * 0.9)
    score = round(max(15.0, min(100.0, raw_score)), 1)
    rec_map = {
        "ECO": "Excellent eco-driving pattern. Maintain smooth regeneration and steady highway speeds.",
        "NORMAL": "Balanced driving style. Anticipating traffic stops can boost efficiency by 5–10%.",
        "AGGRESSIVE": "Frequent hard acceleration/braking detected. Smooth inputs will save battery energy and reduce thermal stress.",
    }
    return {
        "category": category,
        "cluster_id": cluster_id,
        "efficiency_score_0_100": score,
        "recommendation": rec_map.get(category, rec_map["NORMAL"]),
    }
