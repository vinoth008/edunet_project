import React, { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'

export default function Sustainability() {
  const { activeVehicleId } = useAuth()
  const [data, setData] = useState(null)

  useEffect(() => {
    if (!activeVehicleId) return
    api.get(`/analytics/sustainability/${activeVehicleId}/`).then((res) => setData(res.data))
  }, [activeVehicleId])

  if (!data) return <div className="text-sm text-slate-400">Loading sustainability analytics...</div>

  const chart = [
    { name: 'EV Emissions', kg: data.ev_co2_kg },
    { name: 'ICE Baseline', kg: data.ice_baseline_co2_kg },
    { name: 'CO₂ Saved', kg: data.co2_saved_kg },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Sustainability &amp; Carbon Analytics</h1>
        <p className="text-xs text-slate-400">Grid factor: {data.grid_factor_kg_per_kwh} kg CO₂/kWh · ICE baseline: {data.ice_baseline_co2_kg_per_km} kg CO₂/km</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-4">
        <div className="rounded-2xl border border-emerald-500/30 bg-emerald-500/10 p-5">
          <div className="text-xs text-emerald-300">CO₂ Saved</div>
          <div className="mt-1 text-2xl font-bold text-emerald-400">{data.co2_saved_kg} kg</div>
        </div>
        <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
          <div className="text-xs text-slate-400">Impact Score</div>
          <div className="mt-1 text-2xl font-bold text-cyan-400">{data.impact_score_0_100}/100</div>
        </div>
        <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
          <div className="text-xs text-slate-400">Efficiency</div>
          <div className="mt-1 text-2xl font-bold text-white">{data.efficiency_km_per_kwh} km/kWh</div>
        </div>
        <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
          <div className="text-xs text-slate-400">Trees Equivalent / Yr</div>
          <div className="mt-1 text-2xl font-bold text-violet-400">{data.trees_equivalent_yr}</div>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chart}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="name" stroke="#64748b" />
              <YAxis stroke="#64748b" />
              <Tooltip contentStyle={{ backgroundColor: '#0F172A', border: '1px solid #334155', borderRadius: 12 }} />
              <Bar dataKey="kg" fill="#10B981" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}
