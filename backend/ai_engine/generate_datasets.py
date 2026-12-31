"""Deterministic synthetic EV dataset generators for prototype ML training."""
from pathlib import Path

import numpy as np
import pandas as pd


def generate_battery_health_df(n: int = 2000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    age_years = rng.uniform(0.1, 8.0, n)
    charge_cycles = np.clip(age_years * rng.uniform(80, 320, n), 10, 2600)
    avg_temp_c = rng.uniform(18.0, 48.0, n)
    fast_charge_ratio = rng.uniform(0.0, 0.9, n)
    avg_discharge_rate = rng.uniform(0.3, 1.8, n)

    degradation = (
        1.15 * age_years
        + 0.009 * charge_cycles
        + 0.19 * np.maximum(0, avg_temp_c - 25.0)
        + 4.5 * fast_charge_ratio
        + 2.1 * np.maximum(0, avg_discharge_rate - 0.7)
        + rng.normal(0, 0.75, n)
    )
    soh_pct = np.clip(100.0 - degradation, 58.0, 100.0)
    return pd.DataFrame(
        {
            "age_years": np.round(age_years, 2),
            "charge_cycles": np.round(charge_cycles, 0),
            "avg_temp_c": np.round(avg_temp_c, 2),
            "fast_charge_ratio": np.round(fast_charge_ratio, 3),
            "avg_discharge_rate": np.round(avg_discharge_rate, 3),
            "soh_pct": np.round(soh_pct, 2),
        }
    )


def generate_range_df(n: int = 2000, seed: int = 43) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    soc_pct = rng.uniform(5.0, 100.0, n)
    capacity_kwh = rng.uniform(30.0, 110.0, n)
    avg_speed_kmh = rng.uniform(25.0, 130.0, n)
    ambient_temp_c = rng.uniform(0.0, 48.0, n)
    consumption_kwh_km = rng.uniform(0.12, 0.28, n)
    road_factor = rng.uniform(0.9, 1.25, n)

    speed_penalty = 1.0 + 0.000045 * np.maximum(0, avg_speed_kmh - 65.0) ** 2
    temp_penalty = 1.0 + 0.004 * np.abs(ambient_temp_c - 22.0)
    effective_consumption = consumption_kwh_km * speed_penalty * temp_penalty * road_factor
    available_kwh = capacity_kwh * (soc_pct / 100.0)
    range_km = np.clip(available_kwh / effective_consumption + rng.normal(0, 4.5, n), 5.0, 750.0)

    return pd.DataFrame(
        {
            "soc_pct": np.round(soc_pct, 2),
            "capacity_kwh": np.round(capacity_kwh, 2),
            "avg_speed_kmh": np.round(avg_speed_kmh, 2),
            "ambient_temp_c": np.round(ambient_temp_c, 2),
            "consumption_kwh_km": np.round(consumption_kwh_km, 4),
            "road_factor": np.round(road_factor, 3),
            "range_km": np.round(range_km, 2),
        }
    )


def generate_fault_df(n: int = 2400, seed: int = 44) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n):
        bucket = i % 10
        if bucket < 6:  # NORMAL
            b_temp = rng.uniform(22, 37)
            m_temp = rng.uniform(34, 65)
            volt_dev = rng.uniform(-12, 12)
            curr = rng.uniform(10, 75)
            temp_rate = rng.uniform(-0.2, 0.5)
            label = "NORMAL"
        elif bucket < 8:  # WARNING
            b_temp = rng.uniform(38, 49)
            m_temp = rng.uniform(66, 87)
            volt_dev = rng.uniform(-32, 32)
            curr = rng.uniform(70, 140)
            temp_rate = rng.uniform(0.5, 1.8)
            label = "WARNING"
        else:  # CRITICAL
            b_temp = rng.uniform(50, 68)
            m_temp = rng.uniform(88, 125)
            volt_dev = rng.uniform(-65, 65)
            curr = rng.uniform(120, 230)
            temp_rate = rng.uniform(1.6, 4.5)
            label = "CRITICAL"
        rows.append(
            {
                "battery_temp_c": round(float(b_temp), 2),
                "voltage_v": round(float(400.0 + volt_dev), 2),
                "current_a": round(float(curr), 2),
                "motor_temp_c": round(float(m_temp), 2),
                "temp_change_rate": round(float(temp_rate), 3),
                "fault_category": label,
            }
        )
    return pd.DataFrame(rows)


def generate_driver_df(n: int = 1800, seed: int = 45) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n):
        bucket = i % 3
        if bucket == 0:  # ECO
            accel = rng.uniform(0.3, 1.3)
            braking = int(rng.integers(0, 3))
            speed_var = rng.uniform(2.0, 9.0)
            cons = rng.uniform(0.12, 0.165)
            label = "ECO"
        elif bucket == 1:  # NORMAL
            accel = rng.uniform(1.2, 2.3)
            braking = int(rng.integers(2, 6))
            speed_var = rng.uniform(8.0, 17.0)
            cons = rng.uniform(0.16, 0.21)
            label = "NORMAL"
        else:  # AGGRESSIVE
            accel = rng.uniform(2.2, 4.4)
            braking = int(rng.integers(5, 14))
            speed_var = rng.uniform(16.0, 34.0)
            cons = rng.uniform(0.205, 0.32)
            label = "AGGRESSIVE"
        rows.append(
            {
                "avg_acceleration": round(float(accel), 3),
                "hard_braking_count": braking,
                "speed_variance": round(float(speed_var), 2),
                "energy_consumption_kwh_km": round(float(cons), 4),
                "category": label,
            }
        )
    return pd.DataFrame(rows)


def generate_charging_df(n: int = 1500, seed: int = 46) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    start_soc = rng.uniform(5.0, 75.0, n)
    target_soc = np.clip(start_soc + rng.uniform(10.0, 75.0, n), 20.0, 100.0)
    capacity_kwh = rng.uniform(35.0, 100.0, n)
    charger_power_kw = rng.choice([3.3, 7.4, 11.0, 22.0, 50.0, 120.0], size=n)
    ambient_temp_c = rng.uniform(5.0, 45.0, n)

    energy_needed = capacity_kwh * ((target_soc - start_soc) / 100.0) / 0.90
    taper_factor = np.where(target_soc > 80.0, 1.18, 1.0)
    temp_factor = 1.0 + 0.004 * np.maximum(0, 15.0 - ambient_temp_c)
    duration_hours = np.clip(
        (energy_needed / charger_power_kw) * taper_factor * temp_factor + rng.normal(0, 0.08, n),
        0.1,
        24.0,
    )
    return pd.DataFrame(
        {
            "start_soc_pct": np.round(start_soc, 2),
            "target_soc_pct": np.round(target_soc, 2),
            "capacity_kwh": np.round(capacity_kwh, 2),
            "charger_power_kw": charger_power_kw,
            "ambient_temp_c": np.round(ambient_temp_c, 2),
            "duration_hours": np.round(duration_hours, 3),
        }
    )


def export_all_datasets(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    generate_battery_health_df().to_csv(out_dir / "ev_battery_data.csv", index=False)
    generate_range_df().to_csv(out_dir / "ev_range_data.csv", index=False)
    generate_fault_df().to_csv(out_dir / "ev_fault_data.csv", index=False)
    generate_driver_df().to_csv(out_dir / "ev_driver_data.csv", index=False)
    generate_charging_df().to_csv(out_dir / "ev_charging_data.csv", index=False)
