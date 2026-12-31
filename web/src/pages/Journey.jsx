import React, { useState } from 'react'
import { AlertTriangle, MapPin, Zap } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'

export default function Journey() {
  const { activeVehicleId } = useAuth()
  const [form, setForm] = useState({ source: 'Dharmapuri', destination: 'Bengaluru', distance_km: 138, reserve_soc_pct: 15 })
  const [plan, setPlan] = useState(null)
  const [v2v, setV2v] = useState(null)

  const submitPlan = (e) => {
    e.preventDefault()
    if (!activeVehicleId) return
    api.post('/journeys/plan/', { vehicle_id: activeVehicleId, ...form }).then((res) => setPlan(res.data))
  }

  const findPeers = () => {
    if (!activeVehicleId) return
    api.post('/journeys/v2v-match/', { vehicle_id: activeVehicleId, needed_kwh: 5.0 }).then((res) => setV2v(res.data))
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Intelligent Journey Planner &amp; Emergency Rescue</h1>
        <p className="text-xs text-slate-400">Trip energy forecast, charging stop planner, and conceptual EV-to-EV peer matcher</p>
      </div>

      <form onSubmit={submitPlan} className="grid gap-4 rounded-2xl border border-slate-800 bg-[#0F172A] p-5 sm:grid-cols-4">
        <input
          value={form.source}
          onChange={(e) => setForm({ ...form, source: e.target.value })}
          placeholder="Source"
          className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white"
        />
        <input
          value={form.destination}
          onChange={(e) => setForm({ ...form, destination: e.target.value })}
          placeholder="Destination"
          className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white"
        />
        <input
          type="number"
          value={form.distance_km}
          onChange={(e) => setForm({ ...form, distance_km: Number(e.target.value) })}
          placeholder="Distance km"
          className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white"
        />
        <button type="submit" className="rounded-xl bg-cyan-500 py-2 text-sm font-semibold text-slate-950 hover:bg-cyan-400">
          Plan Route
        </button>
      </form>

      {plan && (
        <div className="space-y-4">
          {plan.rescue_triggered && (
            <div className="flex items-start gap-3 rounded-2xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-200">
              <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-rose-400" />
              <div>
                <div className="font-semibold">Emergency Energy Rescue Triggered</div>
                <div className="text-xs text-rose-300">
                  Arrival SOC would drop below reserve. Recommended stop added below (limp range: {plan.emergency_limp_range_km} km).
                </div>
              </div>
            </div>
          )}

          <div className="grid gap-4 sm:grid-cols-4">
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Energy Required</div>
              <div className="mt-1 text-2xl font-bold text-white">{plan.predicted_energy_kwh} kWh</div>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Current Est. Range</div>
              <div className="mt-1 text-2xl font-bold text-cyan-400">{plan.estimated_remaining_range_km} km</div>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Arrival SOC</div>
              <div className="mt-1 text-2xl font-bold text-emerald-400">{plan.estimated_arrival_soc_pct}%</div>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Charging Stops</div>
              <div className="mt-1 text-2xl font-bold text-violet-400">{plan.charging_stops.length}</div>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="text-sm font-semibold text-white">Corridor Fast-Charging Stations</h2>
              <button
                onClick={findPeers}
                className="inline-flex items-center gap-1.5 rounded-lg border border-violet-500/30 bg-violet-500/10 px-3 py-1.5 text-xs font-medium text-violet-300"
              >
                <Zap className="h-3.5 w-3.5" /> Match EV-to-EV Peers (Concept)
              </button>
            </div>
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {plan.corridor_stations.map((s) => (
                <div key={s.id} className="rounded-xl border border-slate-800 bg-slate-900/60 p-3">
                  <div className="flex items-center gap-2 text-sm font-medium text-white">
                    <MapPin className="h-4 w-4 text-cyan-400" /> {s.name}
                  </div>
                  <div className="mt-1 text-xs text-slate-400">
                    {s.km_from_start} km · {s.power_kw} kW DC · Available
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {v2v && (
        <div className="rounded-2xl border border-violet-500/30 bg-violet-500/10 p-5">
          <div className="mb-2 text-sm font-semibold text-violet-200">Conceptual EV-to-EV Energy Sharing Matches</div>
          <p className="mb-3 text-xs text-violet-300">{v2v.note}</p>
          <div className="grid gap-3 sm:grid-cols-3">
            {v2v.matched_peers.map((p) => (
              <div key={p.peer_id} className="rounded-xl bg-slate-900/80 p-3 text-xs">
                <div className="font-semibold text-white">{p.model} ({p.peer_id})</div>
                <div className="text-slate-400">{p.distance_km} km away · {p.surplus_soc_pct}% SOC · Share up to {p.max_share_kwh} kWh</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
