import React, { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'

export default function DriverAnalytics() {
  const { activeVehicleId } = useAuth()
  const [form, setForm] = useState({ avg_acceleration: 1.4, hard_braking_count: 2, speed_variance: 10.5, energy_consumption_kwh_km: 0.165 })
  const [res, setRes] = useState(null)

  const analyze = (e) => {
    e.preventDefault()
    if (!activeVehicleId) return
    api.post('/analytics/driver/analyze/', { vehicle_id: activeVehicleId, ...form }).then((r) => setRes(r.data))
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Driver Behaviour Intelligence</h1>
        <p className="text-xs text-slate-400">Decision Tree classification + K-Means driving style clustering</p>
      </div>

      <form onSubmit={analyze} className="grid gap-4 rounded-2xl border border-slate-800 bg-[#0F172A] p-5 sm:grid-cols-5">
        <input type="number" step="0.1" value={form.avg_acceleration} onChange={(e) => setForm({ ...form, avg_acceleration: Number(e.target.value) })} placeholder="Accel m/s²" className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white" />
        <input type="number" value={form.hard_braking_count} onChange={(e) => setForm({ ...form, hard_braking_count: Number(e.target.value) })} placeholder="Hard brakes" className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white" />
        <input type="number" step="0.5" value={form.speed_variance} onChange={(e) => setForm({ ...form, speed_variance: Number(e.target.value) })} placeholder="Speed variance" className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white" />
        <input type="number" step="0.005" value={form.energy_consumption_kwh_km} onChange={(e) => setForm({ ...form, energy_consumption_kwh_km: Number(e.target.value) })} placeholder="kWh/km" className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white" />
        <button type="submit" className="rounded-xl bg-cyan-500 py-2 text-sm font-semibold text-slate-950">Analyze Style</button>
      </form>

      {res && (
        <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-6">
          <div className="mb-3 flex items-center gap-4">
            <span className="rounded-xl bg-cyan-500/15 px-4 py-2 text-xl font-bold text-cyan-300">{res.category}</span>
            <span className="text-3xl font-bold text-white">{res.efficiency_score_0_100}<span className="text-sm text-slate-400"> /100</span></span>
            <span className="text-xs text-violet-400">Cluster #{res.cluster_id}</span>
          </div>
          <p className="text-sm text-slate-300">{res.recommendation}</p>
        </div>
      )}
    </div>
  )
}
