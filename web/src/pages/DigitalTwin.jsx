import React, { useEffect, useState } from 'react'
import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'

export default function DigitalTwin() {
  const { activeVehicleId } = useAuth()
  const [params, setParams] = useState({
    daily_km: 60,
    avg_temp_c: 30,
    fast_charge_level: 'LOW',
    driving_style: 'NORMAL',
    charging_frequency: 'NORMAL',
  })
  const [sim, setSim] = useState(null)

  const runSim = (override = params) => {
    api
      .post('/battery/digital-twin/', { vehicle_id: activeVehicleId || undefined, ...override })
      .then((res) => setSim(res.data))
  }

  useEffect(() => {
    runSim(params)
  }, [activeVehicleId])

  const mergedCurve = sim
    ? sim.selected_scenario.curve.map((pt, i) => ({
        label: pt.label,
        selected: pt.soh_pct,
        friendly: sim.comparison.battery_friendly.curve[i].soh_pct,
        stress: sim.comparison.high_stress.curve[i].soh_pct,
      }))
    : []

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Battery Digital Twin &amp; 5-Year Simulator</h1>
        <p className="text-xs text-slate-400">
          Signature innovation: simulate how driving, heat, and fast-charging habits impact 5-year battery health.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="space-y-4 rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
          <div>
            <div className="mb-1 flex justify-between text-xs text-slate-300">
              <span>Daily Distance</span>
              <span className="font-semibold text-cyan-400">{params.daily_km} km</span>
            </div>
            <input
              type="range"
              min="20"
              max="200"
              value={params.daily_km}
              onChange={(e) => setParams({ ...params, daily_km: Number(e.target.value) })}
              className="w-full accent-cyan-500"
            />
          </div>

          <div>
            <div className="mb-1 flex justify-between text-xs text-slate-300">
              <span>Average Ambient Temp</span>
              <span className="font-semibold text-amber-400">{params.avg_temp_c} °C</span>
            </div>
            <input
              type="range"
              min="20"
              max="50"
              value={params.avg_temp_c}
              onChange={(e) => setParams({ ...params, avg_temp_c: Number(e.target.value) })}
              className="w-full accent-amber-500"
            />
          </div>

          <select
            value={params.fast_charge_level}
            onChange={(e) => setParams({ ...params, fast_charge_level: e.target.value })}
            className="w-full rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-xs text-white"
          >
            <option value="LOW">Fast Charging: Low</option>
            <option value="MEDIUM">Fast Charging: Medium</option>
            <option value="HIGH">Fast Charging: High</option>
          </select>

          <select
            value={params.driving_style}
            onChange={(e) => setParams({ ...params, driving_style: e.target.value })}
            className="w-full rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-xs text-white"
          >
            <option value="ECO">Driving Style: Eco</option>
            <option value="NORMAL">Driving Style: Normal</option>
            <option value="AGGRESSIVE">Driving Style: Aggressive</option>
          </select>

          <button
            onClick={() => runSim(params)}
            className="w-full rounded-xl bg-gradient-to-r from-cyan-500 to-violet-600 py-2.5 text-xs font-semibold text-white"
          >
            Simulate 5-Year Trajectory
          </button>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5 lg:col-span-2">
          <h2 className="mb-4 text-sm font-semibold text-white">Scenario Comparison (Selected vs Friendly vs High Stress)</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={mergedCurve}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="label" stroke="#64748b" />
                <YAxis stroke="#64748b" domain={[60, 100]} />
                <Tooltip contentStyle={{ backgroundColor: '#0F172A', border: '1px solid #334155', borderRadius: 12 }} />
                <Legend />
                <Line type="monotone" dataKey="friendly" name="Battery-Friendly" stroke="#10B981" strokeWidth={2.5} />
                <Line type="monotone" dataKey="selected" name="Your Scenario" stroke="#06B6D4" strokeWidth={3} />
                <Line type="monotone" dataKey="stress" name="High Stress" stroke="#EF4444" strokeWidth={2.5} strokeDasharray="5 5" />
              </LineChart>
            </ResponsiveContainer>
          </div>
          {sim && (
            <div className="mt-4 grid grid-cols-3 gap-3 text-center">
              <div className="rounded-xl bg-emerald-500/10 p-3">
                <div className="text-[11px] text-emerald-300">Friendly 5-Yr</div>
                <div className="text-lg font-bold text-emerald-400">{sim.comparison.battery_friendly.projected_5yr_soh_pct}%</div>
              </div>
              <div className="rounded-xl bg-cyan-500/10 p-3">
                <div className="text-[11px] text-cyan-300">Your Scenario 5-Yr</div>
                <div className="text-lg font-bold text-cyan-400">{sim.selected_scenario.projected_5yr_soh_pct}%</div>
              </div>
              <div className="rounded-xl bg-rose-500/10 p-3">
                <div className="text-[11px] text-rose-300">High Stress 5-Yr</div>
                <div className="text-lg font-bold text-rose-400">{sim.comparison.high_stress.projected_5yr_soh_pct}%</div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
