"""Physics-informed Battery Digital Twin & 5-year degradation simulator."""


def simulate_five_year_soh(
    initial_soh_pct: float = 95.0,
    daily_km: float = 55.0,
    avg_temp_c: float = 29.0,
    fast_charge_level: str = "LOW",  # LOW | MEDIUM | HIGH
    driving_style: str = "NORMAL",   # ECO | NORMAL | AGGRESSIVE
    charging_frequency: str = "NORMAL",  # NORMAL | FREQUENT
) -> dict:
    fast_map = {"LOW": 0.15, "MEDIUM": 0.45, "HIGH": 0.80}
    style_map = {"ECO": 0.85, "NORMAL": 1.0, "AGGRESSIVE": 1.28}
    freq_map = {"NORMAL": 1.0, "FREQUENT": 1.18}

    fc_ratio = fast_map.get(fast_charge_level.upper(), 0.25)
    style_mult = style_map.get(driving_style.upper(), 1.0)
    freq_mult = freq_map.get(charging_frequency.upper(), 1.0)
    temp_mult = 1.0 + 0.025 * max(0.0, avg_temp_c - 25.0)
    annual_km_mult = 0.7 + (daily_km / 80.0) * 0.6

    base_annual_drop = 1.35 * (1.0 + fc_ratio * 0.9) * style_mult * freq_mult * temp_mult * annual_km_mult

    curve = []
    current = float(initial_soh_pct)
    for year in range(6):
        curve.append({"year": year, "label": "Now" if year == 0 else f"Yr {year}", "soh_pct": round(current, 2)})
        # Slightly nonlinear aging factor
        current = max(55.0, current - base_annual_drop * (1.0 + year * 0.03))

    replacement_year = None
    if current > 70.0:
        est_years = round((initial_soh_pct - 70.0) / max(0.5, base_annual_drop), 1)
    else:
        est_years = round((initial_soh_pct - 70.0) / max(0.5, base_annual_drop), 1)
        replacement_year = max(1, int(est_years))

    tips = []
    if fc_ratio >= 0.45:
        tips.append("Reduce DC fast-charging share below 30% to slow lithium plating.")
    if avg_temp_c >= 35.0:
        tips.append("Park in shade or pre-condition battery before charging in high ambient heat.")
    if driving_style.upper() == "AGGRESSIVE":
        tips.append("Switching to Eco driving reduces peak C-rate stress and extends pack life.")
    if not tips:
        tips.append("Operating profile is battery-friendly. Keep daily SOC between 20% and 80%.")

    return {
        "initial_soh_pct": round(initial_soh_pct, 2),
        "projected_5yr_soh_pct": curve[-1]["soh_pct"],
        "annual_degradation_pct": round(base_annual_drop, 2),
        "estimated_years_to_70_soh": est_years,
        "replacement_alert_year": replacement_year,
        "curve": curve,
        "self_recovery_advice": tips,
    }
