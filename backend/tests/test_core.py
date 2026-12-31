import pytest

from ai_engine.digital_twin import simulate_five_year_soh
from ai_engine.optimizer import recommend_charging_plan
from ai_engine.routing import plan_journey_and_rescue
from ai_engine.sustainability import compute_sustainability_metrics


def test_digital_twin_stress_degrades_faster():
    friendly = simulate_five_year_soh(95.0, daily_km=40, avg_temp_c=24, fast_charge_level="LOW", driving_style="ECO")
    stress = simulate_five_year_soh(95.0, daily_km=140, avg_temp_c=42, fast_charge_level="HIGH", driving_style="AGGRESSIVE")
    assert stress["projected_5yr_soh_pct"] < friendly["projected_5yr_soh_pct"]
    assert len(friendly["curve"]) == 6


def test_smart_charging_math_and_savings():
    plan = recommend_charging_plan(
        current_soc_pct=30.0,
        battery_capacity_kwh=75.0,
        next_journey_km=80.0,
        charger_power_kw=7.0,
        base_tariff_per_kwh=8.0,
        charging_efficiency=0.90,
    )
    assert plan["recommended_target_soc_pct"] >= 80.0
    assert plan["energy_required_kwh"] == pytest.approx(41.67, abs=0.2)
    assert plan["estimated_savings_vs_peak"] > 0


def test_journey_triggers_emergency_rescue_on_low_soc():
    plan = plan_journey_and_rescue(
        source="Dharmapuri",
        destination="Bengaluru",
        distance_km=180.0,
        start_soc_pct=25.0,
        battery_capacity_kwh=45.0,
        consumption_kwh_per_km=0.16,
        reserve_soc_pct=15.0,
    )
    assert plan["rescue_triggered"] is True
    assert len(plan["charging_stops"]) >= 1


def test_sustainability_positive_co2_savings():
    metrics = compute_sustainability_metrics(distance_km=1000.0, electricity_kwh=160.0)
    assert metrics["co2_saved_kg"] > 0
    assert 0 <= metrics["impact_score_0_100"] <= 100
