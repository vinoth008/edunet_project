import React, { useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'

export default function Maintenance() {
  const { activeVehicleId } = useAuth()
  const [report, setReport] = useState(null)

  const runCheck = () => {
    if (!activeVehicleId) return
    api.post('/maintenance/predict/', { vehicle_id: activeVehicleId }).then((res) => setReport(res.data))
  }

  useEffect(() => {
    runCheck()
  }, [activeVehicleId])

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Predictive Maintenance &amp; Fault Detection</h1>
          <p className="text-xs text-slate-400">Random Forest fault classifier + Isolation Forest anomaly detector</p>
        </div>
        <button onClick={runCheck} className="rounded-xl bg-cyan-500 px-4 py-2 text-xs font-semibold text-slate-950">
          Run Diagnostic Scan
        </button>
      </div>

      {report && (
        <div className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-4">
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Fault Category</div>
              <div className={`mt-1 text-2xl font-bold ${report.fault_category === 'CRITICAL' ? 'text-rose-400' : report.fault_category === 'WARNING' ? 'text-amber-400' : 'text-emerald-400'}`}>
                {report.fault_category}
              </div>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Risk Score</div>
              <div className="mt-1 text-2xl font-bold text-white">{report.risk_score_0_100}/100</div>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Anomaly Detected</div>
              <div className="mt-1 text-2xl font-bold text-violet-400">{report.is_anomaly ? 'YES' : 'NO'}</div>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
              <div className="text-xs text-slate-400">Subsystem</div>
              <div className="mt-1 text-2xl font-bold text-cyan-400">{report.primary_subsystem}</div>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
            <h2 className="mb-2 text-sm font-semibold text-white">AI Maintenance Recommendation</h2>
            <p className="text-sm text-slate-300">{report.recommendation}</p>
            <p className="mt-3 text-[11px] text-slate-500">{report.disclaimer}</p>
          </div>
        </div>
      )}
    </div>
  )
}
