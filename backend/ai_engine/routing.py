"""Dijkstra corridor router, Emergency Energy Rescue, and conceptual EV-to-EV matching."""
import heapq

SAMPLE_CORRIDOR_STATIONS = [
    {"id": "S1", "name": "Dharmapuri Hub DC", "km_from_start": 0, "lat": 12.1277, "lng": 78.1579, "power_kw": 60, "available": True},
    {"id": "S2", "name": "Krishnagiri Fast Charge", "km_from_start": 48, "lat": 12.5186, "lng": 78.2137, "power_kw": 50, "available": True},
    {"id": "S3", "name": "Hosur EV Plaza", "km_from_start": 96, "lat": 12.7409, "lng": 77.8253, "power_kw": 120, "available": True},
    {"id": "S4", "name": "Electronic City ChargePoint", "km_from_start": 122, "lat": 12.8452, "lng": 77.6602, "power_kw": 60, "available": True},
    {"id": "S5", "name": "Bengaluru Central Hub", "km_from_start": 138, "lat": 12.9716, "lng": 77.5946, "power_kw": 120, "available": True},
]

DEMO_V2V_PEERS = [
    {"peer_id": "EV-PEER-104", "model": "Tata Nexon EV Max", "distance_km": 2.4, "surplus_soc_pct": 84, "max_share_kwh": 6.0},
    {"peer_id": "EV-PEER-219", "model": "MG ZS EV", "distance_km": 4.8, "surplus_soc_pct": 91, "max_share_kwh": 8.0},
    {"peer_id": "EV-PEER-307", "model": "Hyundai Ioniq 5", "distance_km": 6.1, "surplus_soc_pct": 78, "max_share_kwh": 10.0},
]


def shortest_path_dijkstra(nodes: list[str], edges: list[tuple[str, str, float]], start: str, goal: str):
    adj = {n: [] for n in nodes}
    for u, v, w in edges:
        adj.setdefault(u, []).append((v, w))
        adj.setdefault(v, []).append((u, w))
    dist = {start: 0.0}
    prev = {}
    pq = [(0.0, start)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == goal:
            break
        if d > dist.get(u, float("inf")):
            continue
        for v, w in adj.get(u, []):
            nd = d + w
            if nd < dist.get(v, float("inf")):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    path = []
    cur = goal
    while cur in prev or cur == start:
        path.append(cur)
        if cur == start:
            break
        cur = prev[cur]
    path.reverse()
    return dist.get(goal, float("inf")), path


def plan_journey_and_rescue(
    source: str,
    destination: str,
    distance_km: float,
    start_soc_pct: float,
    battery_capacity_kwh: float,
    consumption_kwh_per_km: float = 0.16,
    reserve_soc_pct: float = 15.0,
) -> dict:
    predicted_energy_kwh = distance_km * consumption_kwh_per_km
    usable_kwh = battery_capacity_kwh * max(0.0, (start_soc_pct - reserve_soc_pct) / 100.0)
    remaining_range_km = (battery_capacity_kwh * (start_soc_pct / 100.0)) / max(0.08, consumption_kwh_per_km)
    arrival_soc_pct = start_soc_pct - (predicted_energy_kwh / max(1.0, battery_capacity_kwh)) * 100.0
    rescue_triggered = arrival_soc_pct < reserve_soc_pct

    stops = []
    if rescue_triggered:
        # Select recommended charging stops spaced along the corridor
        deficit_kwh = predicted_energy_kwh - usable_kwh + (battery_capacity_kwh * 0.10)
        mid_station = SAMPLE_CORRIDOR_STATIONS[1] if distance_km < 120 else SAMPLE_CORRIDOR_STATIONS[2]
        top_up_kwh = round(min(battery_capacity_kwh * 0.70, max(10.0, deficit_kwh)), 2)
        est_minutes = round((top_up_kwh / mid_station["power_kw"]) * 60.0)
        stops.append(
            {
                "station_name": mid_station["name"],
                "distance_km": round(distance_km * 0.5, 1),
                "power_kw": mid_station["power_kw"],
                "lat": mid_station["lat"],
                "lng": mid_station["lng"],
                "recommended_charge_kwh": top_up_kwh,
                "estimated_stop_minutes": est_minutes,
                "reason": "Prevent low-SOC arrival below reserve threshold",
            }
        )

    return {
        "source": source,
        "destination": destination,
        "distance_km": round(distance_km, 1),
        "predicted_energy_kwh": round(predicted_energy_kwh, 2),
        "estimated_remaining_range_km": round(remaining_range_km, 1),
        "start_soc_pct": round(start_soc_pct, 1),
        "estimated_arrival_soc_pct": round(max(0.0, arrival_soc_pct), 1),
        "rescue_triggered": rescue_triggered,
        "emergency_limp_range_km": round(remaining_range_km * 1.12, 1) if rescue_triggered else None,
        "charging_stops": stops,
        "corridor_stations": SAMPLE_CORRIDOR_STATIONS,
    }


def match_v2v_peers(current_soc_pct: float, needed_kwh: float = 5.0) -> dict:
    """Conceptual software simulation of EV-to-EV emergency energy sharing."""
    matches = [p for p in DEMO_V2V_PEERS if p["surplus_soc_pct"] >= 75 and p["max_share_kwh"] >= min(needed_kwh, 4.0)]
    return {
        "experimental_concept": True,
        "note": "Conceptual simulation only — does not represent live hardware V2V power transfer.",
        "requesting_soc_pct": round(current_soc_pct, 1),
        "needed_kwh": round(needed_kwh, 2),
        "matched_peers": matches,
    }
