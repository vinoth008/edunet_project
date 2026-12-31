import React, { useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'

export default function Charging() {
  const { activeVehicleId } = useAuth()
  const [form, setForm] = useState({ next_journey_km: 120, charger_power_kw: 7.4, tariff_per_kwh: 8.0 })
  const [plan, setPlan] = useState(null)

  const calculate = (e) => {
    e.preventDefault()
    if (!activeVehicleId) return
    api.post('/charging/recommend/', { vehicle_id: activeVehicleId, ...form }).then((res) => setPlan(res.data))
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Smart Charging Optimizer</h1>
        <p className="text-xs text-slate-400">Off-peak scheduling, duration estimation, and cost savings vs peak tariff</p>
      </div>

      <form onSubmit={calculate} className="grid gap-4 rounded-2xl border border-slate-800 bg-[#0F172A] p-5 sm:grid-cols-4">
        <div>
          <label className="mb-1 block text-xs text-slate-400">Next Journey (km)</label>
          <input
            type="number"
            value={form.next_journey_km}
            onChange={(e) => setForm({ ...form, next_journey_km: Number(e.target.value) })}
            className="w-full rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white"
          />
        </div>
        <div>
          <label className="mb-1 block text-xs text-slate-400">Charger Power (kW)</label>
          <input
            type="number"
            step="0.1"
            value={form.charger_power_kw}
            onChange={(e) => setForm({ ...form, charger_power_kw: Number(e.target.value) })}
            className="w-full rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white"
          />
        </div>
        <div>
          <label className="mb-1 block text-xs text-slate-400">Base Tariff (₹/kWh)</label>
          <input
            type="number"
            step="0.5"
            value={form.tariff_per_kwh}
            onChange={(e) => setForm({ ...form, tariff_per_kwh: Number(e.target.value) })}
            className="w-full rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white"
          />
        </div>
        <div className="flex items-end">
          <button type="submit" className="w-full rounded-xl bg-cyan-500 py-2 text-sm font-semibold text-slate-950 hover:bg-cyan-400">
            Optimize Schedule
          </button>
        </div>
      </form>

      {plan && (
        <>
          <div className="grid gap-4 sm:grid-cols-4">
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Target SOC</div>
              <div className="mt-1 text-2xl font-bold text-cyan-400">{plan.recommended_target_soc_pct}%</div>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Energy Needed</div>
              <div className="mt-1 text-2xl font-bold text-white">{plan.energy_required_kwh} kWh</div>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Est. Duration</div>
              <div className="mt-1 text-2xl font-bold text-violet-400">{plan.estimated_duration_hours} hrs</div>
            </div>
            <div className="rounded-2xl border border-emerald-500/30 bg-emerald-500/10 p-5">
              <div className="text-xs text-emerald-300">Savings vs Peak</div>
              <div className="mt-1 text-2xl font-bold text-emerald-400">₹{plan.estimated_savings_vs_peak}</div>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
            <h2 className="mb-1 text-sm font-semibold text-white">Best Window: {plan.best_window.window} ({plan.best_window.label})</h2>
            <p className="mb-4 text-xs text-slate-400">{plan.note}</p>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={plan.tariff_comparison}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="label" stroke="#64748b" fontSize={11} />
                  <YAxis stroke="#64748b" fontSize={11} />
                  <Tooltip contentStyle={{ backgroundColor: '#0F172A', border: '1px solid #334155', borderRadius: 12 }} />
                  <Bar dataKey="estimated_cost" name="Est. Cost (₹)" fill="#8B5CF6" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
