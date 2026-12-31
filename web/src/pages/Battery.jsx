import React, { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'

export default function Battery() {
  const { activeVehicleId } = useAuth()
  const [result, setResult] = useState(null)
  const [busy, setBusy] = useState(false)

  const runPrediction = () => {
    if (!activeVehicleId) return
    setBusy(true)
    api
      .post('/battery/predict/', { vehicle_id: activeVehicleId })
      .then((res) => setResult(res.data))
      .finally(() => setBusy(false))
  }

  useEffect(() => {
    runPrediction()
  }, [activeVehicleId])

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">AI Battery Intelligence</h1>
          <p className="text-xs text-slate-400">Random Forest SOH prediction &amp; thermal risk classification</p>
        </div>
        <button
          onClick={runPrediction}
          disabled={busy}
          className="rounded-xl bg-cyan-500 px-4 py-2 text-xs font-semibold text-slate-950 hover:bg-cyan-400"
        >
          {busy ? 'Predicting...' : 'Run SOH Prediction'}
        </button>
      </div>

      {result && (
        <>
          <div className="grid gap-4 sm:grid-cols-4">
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Predicted SOH</div>
              <div className="mt-1 text-3xl font-bold text-emerald-400">{result.predicted_soh_pct}%</div>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Thermal Risk</div>
              <div className="mt-1 text-2xl font-bold text-cyan-300">{result.temp_risk_level}</div>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Annual Degradation</div>
              <div className="mt-1 text-2xl font-bold text-violet-400">{result.degradation_rate_per_yr}% / yr</div>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Est. Years to 70% SOH</div>
              <div className="mt-1 text-2xl font-bold text-white">{result.estimated_years_to_70_soh} yrs</div>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
            <h2 className="mb-4 text-sm font-semibold text-white">5-Year Projected Battery Health (%)</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={result.five_year_forecast}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="label" stroke="#64748b" />
                  <YAxis stroke="#64748b" domain={[60, 100]} />
                  <Tooltip contentStyle={{ backgroundColor: '#0F172A', border: '1px solid #334155', borderRadius: 12 }} />
                  <Bar dataKey="soh_pct" fill="#06B6D4" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
            <h2 className="mb-2 text-sm font-semibold text-white">Self-Recovery &amp; Longevity Advice</h2>
            <ul className="list-disc space-y-1 pl-5 text-sm text-slate-300">
              {result.recommendations.map((tip, i) => (
                <li key={i}>{tip}</li>
              ))}
            </ul>
          </div>
        </>
      )}
    </div>
  )
}
