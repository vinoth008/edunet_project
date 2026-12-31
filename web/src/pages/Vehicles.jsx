import React, { useState } from 'react'
import { Flame, Play } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'

const SCENARIOS = [
  'NORMAL',
  'OVERHEATING',
  'FAST_DISCHARGE',
  'MOTOR_ANOMALY',
  'VOLTAGE_INSTABILITY',
  'AGGRESSIVE_DRIVING',
  'CHARGING_ANOMALY',
]

export default function Vehicles() {
  const { vehicles, activeVehicleId, selectVehicle, refreshVehicles } = useAuth()
  const [simResult, setSimResult] = useState(null)

  const triggerSim = async (scenario) => {
    if (!activeVehicleId) return
    const { data } = await api.post(`/vehicles/${activeVehicleId}/simulate/`, { scenario, count: 4 })
    setSimResult(data)
    refreshVehicles()
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Vehicles &amp; Live Scenario Injector</h1>
        <p className="text-xs text-slate-400">Select an EV and inject simulated telemetry bursts to test alerts and ML fault models.</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        {vehicles.map((v) => (
          <div
            key={v.id}
            onClick={() => selectVehicle(v.id)}
            className={`cursor-pointer rounded-2xl border p-5 transition ${
              v.id === activeVehicleId ? 'border-cyan-500 bg-cyan-500/10' : 'border-slate-800 bg-[#0F172A] hover:border-slate-700'
            }`}
          >
            <div className="text-lg font-bold text-white">{v.name}</div>
            <div className="text-xs text-slate-400">{v.manufacturer} {v.model} · {v.registration_no}</div>
            <div className="mt-3 flex gap-4 text-xs text-slate-300">
              <span>SOC: <b>{v.current_soc_pct}%</b></span>
              <span>SOH: <b>{v.current_soh_pct}%</b></span>
              <span>Pack: <b>{v.battery_capacity_kwh} kWh</b></span>
            </div>
          </div>
        ))}
      </div>

      <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
        <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-white">
          <Flame className="h-4 w-4 text-amber-400" /> Trigger Simulated Telemetry Scenario
        </div>
        <div className="flex flex-wrap gap-2">
          {SCENARIOS.map((sc) => (
            <button
              key={sc}
              onClick={() => triggerSim(sc)}
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-xs font-medium text-slate-200 hover:border-cyan-500 hover:text-cyan-300"
            >
              <Play className="h-3 w-3" /> {sc.replace('_', ' ')}
            </button>
          ))}
        </div>
        {simResult && (
          <div className="mt-4 rounded-xl border border-cyan-500/30 bg-cyan-500/10 p-3 text-xs text-cyan-200">
            Injected <b>{simResult.readings_created}</b> readings for <b>{simResult.scenario}</b> — Fault status:{' '}
            <b>{simResult.fault_assessment.fault_category}</b> (Battery {simResult.latest_reading.battery_temp_c}°C, Motor{' '}
            {simResult.latest_reading.motor_temp_c}°C). Alerts created: <b>{simResult.alerts_created.length}</b>.
          </div>
        )}
      </div>
    </div>
  )
}
