"""Sustainability & CO2 savings calculator using configurable regional grid factors."""


def compute_sustainability_metrics(
    distance_km: float,
    electricity_kwh: float,
    grid_factor_kg_per_kwh: float = 0.71,
    ice_baseline_co2_kg_per_km: float = 0.192,
) -> dict:
    ev_co2_kg = electricity_kwh * grid_factor_kg_per_kwh
    ice_co2_kg = distance_km * ice_baseline_co2_kg_per_km
    co2_saved_kg = max(0.0, ice_co2_kg - ev_co2_kg)
    efficiency_km_per_kwh = distance_km / max(0.1, electricity_kwh)

    # Impact score weighted by efficiency and emissions savings ratio
    savings_ratio = co2_saved_kg / max(0.1, ice_co2_kg)
    impact_score = min(100.0, max(10.0, 50.0 * savings_ratio + min(50.0, efficiency_km_per_kwh * 7.2)))

    return {
        "distance_km": round(distance_km, 2),
        "electricity_kwh": round(electricity_kwh, 2),
        "grid_factor_kg_per_kwh": grid_factor_kg_per_kwh,
        "ice_baseline_co2_kg_per_km": ice_baseline_co2_kg_per_km,
        "ev_co2_kg": round(ev_co2_kg, 2),
        "ice_baseline_co2_kg": round(ice_co2_kg, 2),
        "co2_saved_kg": round(co2_saved_kg, 2),
        "trees_equivalent_yr": round(co2_saved_kg / 21.77, 2),
        "efficiency_km_per_kwh": round(efficiency_km_per_kwh, 2),
        "impact_score_0_100": round(impact_score, 1),
    }
