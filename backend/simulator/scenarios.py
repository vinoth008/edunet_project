"""Simulated EV telemetry generator supporting normal and fault scenarios."""
import random

SCENARIOS = {
    "NORMAL": {
        "soc_delta": (-0.6, -0.1),
        "voltage_offset": (-8.0, 8.0),
        "current_a": (20.0, 65.0),
        "battery_temp_c": (26.0, 35.0),
        "motor_temp_c": (38.0, 58.0),
        "speed_kmh": (35.0, 75.0),
        "acceleration_ms2": (-0.8, 1.5),
        "consumption": (0.14, 0.18),
        "ambient_temp_c": (22.0, 32.0),
    },
    "OVERHEATING": {
        "soc_delta": (-1.2, -0.4),
        "voltage_offset": (-14.0, 6.0),
        "current_a": (90.0, 160.0),
        "battery_temp_c": (48.0, 62.0),
        "motor_temp_c": (76.0, 98.0),
        "speed_kmh": (75.0, 125.0),
        "acceleration_ms2": (1.2, 3.2),
        "consumption": (0.21, 0.28),
        "ambient_temp_c": (36.0, 46.0),
    },
    "FAST_DISCHARGE": {
        "soc_delta": (-4.5, -2.0),
        "voltage_offset": (-28.0, -10.0),
        "current_a": (120.0, 210.0),
        "battery_temp_c": (39.0, 49.0),
        "motor_temp_c": (68.0, 86.0),
        "speed_kmh": (95.0, 140.0),
        "acceleration_ms2": (1.8, 3.8),
        "consumption": (0.24, 0.34),
        "ambient_temp_c": (28.0, 38.0),
    },
    "MOTOR_ANOMALY": {
        "soc_delta": (-1.5, -0.5),
        "voltage_offset": (-18.0, 10.0),
        "current_a": (70.0, 135.0),
        "battery_temp_c": (33.0, 42.0),
        "motor_temp_c": (88.0, 118.0),
        "speed_kmh": (45.0, 90.0),
        "acceleration_ms2": (-1.0, 2.2),
        "consumption": (0.22, 0.31),
        "ambient_temp_c": (26.0, 34.0),
    },
    "VOLTAGE_INSTABILITY": {
        "soc_delta": (-0.9, -0.2),
        "voltage_offset": (-55.0, 45.0),
        "current_a": (15.0, 120.0),
        "battery_temp_c": (34.0, 45.0),
        "motor_temp_c": (45.0, 70.0),
        "speed_kmh": (30.0, 70.0),
        "acceleration_ms2": (-1.5, 2.0),
        "consumption": (0.18, 0.25),
        "ambient_temp_c": (24.0, 34.0),
    },
    "AGGRESSIVE_DRIVING": {
        "soc_delta": (-2.4, -0.9),
        "voltage_offset": (-20.0, 12.0),
        "current_a": (85.0, 175.0),
        "battery_temp_c": (36.0, 46.0),
        "motor_temp_c": (62.0, 82.0),
        "speed_kmh": (65.0, 135.0),
        "acceleration_ms2": (2.2, 4.4),
        "consumption": (0.22, 0.31),
        "ambient_temp_c": (25.0, 36.0),
    },
    "CHARGING_ANOMALY": {
        "soc_delta": (0.2, 1.5),
        "voltage_offset": (-38.0, 32.0),
        "current_a": (-95.0, -25.0),
        "battery_temp_c": (43.0, 56.0),
        "motor_temp_c": (28.0, 38.0),
        "speed_kmh": (0.0, 0.0),
        "acceleration_ms2": (0.0, 0.0),
        "consumption": (0.0, 0.02),
        "ambient_temp_c": (26.0, 38.0),
    },
}


def generate_reading_payload(vehicle, scenario: str = "NORMAL", rng=None):
    rng = rng or random.Random()
    key = scenario.upper() if scenario.upper() in SCENARIOS else "NORMAL"
    spec = SCENARIOS[key]

    new_soc = max(2.0, min(100.0, vehicle.current_soc_pct + rng.uniform(*spec["soc_delta"])))
    voltage = max(220.0, vehicle.nominal_voltage_v + rng.uniform(*spec["voltage_offset"]))
    battery_temp = round(rng.uniform(*spec["battery_temp_c"]), 2)
    motor_temp = round(rng.uniform(*spec["motor_temp_c"]), 2)

    return {
        "soc_pct": round(new_soc, 2),
        "soh_pct": round(vehicle.current_soh_pct, 2),
        "voltage_v": round(voltage, 2),
        "current_a": round(rng.uniform(*spec["current_a"]), 2),
        "battery_temp_c": battery_temp,
        "motor_temp_c": motor_temp,
        "speed_kmh": round(rng.uniform(*spec["speed_kmh"]), 2),
        "acceleration_ms2": round(rng.uniform(*spec["acceleration_ms2"]), 2),
        "energy_consumption_kwh_km": round(rng.uniform(*spec["consumption"]), 4),
        "ambient_temp_c": round(rng.uniform(*spec["ambient_temp_c"]), 2),
        "scenario_tag": key,
    }
