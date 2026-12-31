"""Smart charging cost, duration, and off-peak scheduling optimizer."""

TARIFF_BANDS = [
    {"window": "00:00 - 06:00", "label": "Off-Peak Night", "multiplier": 0.72},
    {"window": "06:00 - 10:00", "label": "Morning Mid", "multiplier": 1.00},
    {"window": "10:00 - 17:00", "label": "Solar Midday", "multiplier": 0.85},
    {"window": "17:00 - 22:00", "label": "Peak Evening", "multiplier": 1.35},
    {"window": "22:00 - 00:00", "label": "Late Off-Peak", "multiplier": 0.78},
]


def recommend_charging_plan(
    current_soc_pct: float,
    battery_capacity_kwh: float,
    next_journey_km: float = 80.0,
    efficiency_kwh_per_km: float = 0.16,
    charger_power_kw: float = 7.4,
    base_tariff_per_kwh: float = 8.0,
    charging_efficiency: float = 0.90,
) -> dict:
    needed_for_trip_pct = (next_journey_km * efficiency_kwh_per_km / max(1.0, battery_capacity_kwh)) * 100.0
    # Add 20% safety buffer, capped at 90% for daily battery health unless trip demands more
    recommended_target_pct = min(100.0, max(80.0 if needed_for_trip_pct <= 60.0 else needed_for_trip_pct + 20.0, current_soc_pct))
    recommended_target_pct = round(min(100.0, recommended_target_pct), 1)

    delta_pct = max(0.0, recommended_target_pct - current_soc_pct)
    energy_required_kwh = (battery_capacity_kwh * (delta_pct / 100.0)) / charging_efficiency
    duration_hours = energy_required_kwh / max(1.0, charger_power_kw)
    peak_cost = energy_required_kwh * base_tariff_per_kwh * 1.35
    offpeak_cost = energy_required_kwh * base_tariff_per_kwh * 0.72
    standard_cost = energy_required_kwh * base_tariff_per_kwh

    options = []
    for band in TARIFF_BANDS:
        cost = round(energy_required_kwh * base_tariff_per_kwh * band["multiplier"], 2)
        options.append(
            {
                "window": band["window"],
                "label": band["label"],
                "tariff_per_kwh": round(base_tariff_per_kwh * band["multiplier"], 2),
                "estimated_cost": cost,
            }
        )
    best = min(options, key=lambda x: x["estimated_cost"])

    return {
        "current_soc_pct": round(current_soc_pct, 1),
        "recommended_target_soc_pct": recommended_target_pct,
        "energy_required_kwh": round(energy_required_kwh, 2),
        "estimated_duration_hours": round(duration_hours, 2),
        "estimated_cost_standard": round(standard_cost, 2),
        "estimated_cost_offpeak": round(offpeak_cost, 2),
        "estimated_savings_vs_peak": round(max(0.0, peak_cost - offpeak_cost), 2),
        "best_window": best,
        "tariff_comparison": options,
        "note": "Simplified constant-power estimate; real charging curves taper above 80% SOC.",
    }
