"""End-to-end training & evaluation pipeline for all EV Intelligence ML models."""
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from sklearn.cluster import KMeans
from sklearn.ensemble import (
    GradientBoostingRegressor,
    IsolationForest,
    RandomForestClassifier,
    RandomForestRegressor,
)
from sklearn.linear_model import LinearRegression
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from ai_engine.generate_datasets import (
    export_all_datasets,
    generate_battery_health_df,
    generate_charging_df,
    generate_driver_df,
    generate_fault_df,
    generate_range_df,
)

BASE = Path(__file__).resolve().parent
DATASET_DIR = BASE / "dataset"
MODELS_DIR = BASE / "models"


def _reg_metrics(y_true, y_pred):
    return {
        "mae": round(float(mean_absolute_error(y_true, y_pred)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(y_true, y_pred))), 4),
        "r2": round(float(r2_score(y_true, y_pred)), 4),
    }


def train_and_save_all() -> dict:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    export_all_datasets(DATASET_DIR)

    metrics = {
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "data_source": "Deterministic seeded synthetic EV prototype datasets",
        "models": {},
    }

    # 1. Battery Health (SOH)
    bdf = generate_battery_health_df()
    b_features = ["age_years", "charge_cycles", "avg_temp_c", "fast_charge_ratio", "avg_discharge_rate"]
    X_tr, X_te, y_tr, y_te = train_test_split(bdf[b_features], bdf["soh_pct"], test_size=0.2, random_state=42)
    b_rf = RandomForestRegressor(n_estimators=120, random_state=42, n_jobs=-1).fit(X_tr, y_tr)
    b_gbr = GradientBoostingRegressor(random_state=42).fit(X_tr, y_tr)
    joblib.dump({"model": b_rf, "features": b_features, "version": "rf-v1"}, MODELS_DIR / "battery_health.pkl")
    metrics["models"]["battery_health"] = {
        "selected": "RandomForestRegressor",
        "rf": _reg_metrics(y_te, b_rf.predict(X_te)),
        "gbr_comparison": _reg_metrics(y_te, b_gbr.predict(X_te)),
    }

    # 2. Driving Range Prediction
    rdf = generate_range_df()
    r_features = ["soc_pct", "capacity_kwh", "avg_speed_kmh", "ambient_temp_c", "consumption_kwh_km", "road_factor"]
    X_tr, X_te, y_tr, y_te = train_test_split(rdf[r_features], rdf["range_km"], test_size=0.2, random_state=43)
    r_rf = RandomForestRegressor(n_estimators=120, random_state=43, n_jobs=-1).fit(X_tr, y_tr)
    r_lr = LinearRegression().fit(X_tr, y_tr)
    joblib.dump({"model": r_rf, "features": r_features, "version": "rf-v1"}, MODELS_DIR / "range_predictor.pkl")
    metrics["models"]["range_predictor"] = {
        "selected": "RandomForestRegressor",
        "rf": _reg_metrics(y_te, r_rf.predict(X_te)),
        "linear_baseline": _reg_metrics(y_te, r_lr.predict(X_te)),
    }

    # 3. Fault Classification + Anomaly Detection
    fdf = generate_fault_df()
    f_features = ["battery_temp_c", "voltage_v", "current_a", "motor_temp_c", "temp_change_rate"]
    X_tr, X_te, y_tr, y_te = train_test_split(
        fdf[f_features], fdf["fault_category"], test_size=0.2, random_state=44, stratify=fdf["fault_category"]
    )
    f_rf = RandomForestClassifier(n_estimators=120, random_state=44, n_jobs=-1).fit(X_tr, y_tr)
    f_dt = DecisionTreeClassifier(max_depth=5, random_state=44).fit(X_tr, y_tr)
    f_scaler = StandardScaler().fit(fdf[f_features])
    f_iso = IsolationForest(contamination=0.15, random_state=44).fit(f_scaler.transform(fdf[f_features]))
    joblib.dump(
        {"model": f_rf, "tree": f_dt, "iso": f_iso, "scaler": f_scaler, "features": f_features, "version": "rf-iso-v1"},
        MODELS_DIR / "fault_classifier.pkl",
    )
    y_pred = f_rf.predict(X_te)
    metrics["models"]["fault_classifier"] = {
        "selected": "RandomForestClassifier + IsolationForest",
        "accuracy": round(float(accuracy_score(y_te, y_pred)), 4),
        "macro_f1": round(float(f1_score(y_te, y_pred, average="macro")), 4),
    }

    # 4. Driver Behaviour Analysis + K-Means Clustering
    ddf = generate_driver_df()
    d_features = ["avg_acceleration", "hard_braking_count", "speed_variance", "energy_consumption_kwh_km"]
    X_tr, X_te, y_tr, y_te = train_test_split(
        ddf[d_features], ddf["category"], test_size=0.2, random_state=45, stratify=ddf["category"]
    )
    d_dt = DecisionTreeClassifier(max_depth=6, random_state=45).fit(X_tr, y_tr)
    d_scaler = StandardScaler().fit(ddf[d_features])
    d_km = KMeans(n_clusters=3, random_state=45, n_init=10).fit(d_scaler.transform(ddf[d_features]))
    joblib.dump(
        {"model": d_dt, "kmeans": d_km, "scaler": d_scaler, "features": d_features, "version": "dt-km-v1"},
        MODELS_DIR / "driver_classifier.pkl",
    )
    y_pred = d_dt.predict(X_te)
    metrics["models"]["driver_classifier"] = {
        "selected": "DecisionTreeClassifier + KMeans",
        "accuracy": round(float(accuracy_score(y_te, y_pred)), 4),
        "macro_f1": round(float(f1_score(y_te, y_pred, average="macro")), 4),
    }

    # 5. Charging Duration Regression
    cdf = generate_charging_df()
    c_features = ["start_soc_pct", "target_soc_pct", "capacity_kwh", "charger_power_kw", "ambient_temp_c"]
    X_tr, X_te, y_tr, y_te = train_test_split(cdf[c_features], cdf["duration_hours"], test_size=0.2, random_state=46)
    c_rf = RandomForestRegressor(n_estimators=100, random_state=46, n_jobs=-1).fit(X_tr, y_tr)
    joblib.dump({"model": c_rf, "features": c_features, "version": "rf-v1"}, MODELS_DIR / "charging_duration.pkl")
    metrics["models"]["charging_duration"] = {
        "selected": "RandomForestRegressor",
        "rf": _reg_metrics(y_te, c_rf.predict(X_te)),
    }

    with open(MODELS_DIR / "metrics.json", "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2)

    return metrics


if __name__ == "__main__":
    result = train_and_save_all()
    print(json.dumps(result, indent=2))
