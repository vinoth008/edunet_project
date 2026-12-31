import React, { useEffect, useState } from 'react'
import { Activity, BatteryCharging, BrainCircuit, Flame, Gauge, Zap } from 'lucide-react'
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'

function KpiCard({ title, value, unit, icon: Icon, accent = 'cyan' }) {
  const colors = {
    cyan: 'text-cyan-400 bg-cyan-500/10 border-cyan-500/20',
    purple: 'text-violet-400 bg-violet-500/10 border-violet-500/20',
    green: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20',
    amber: 'text-amber-400 bg-amber-500/10 border-amber-500/20',
    red: 'text-rose-400 bg-rose-500/10 border-rose-500/20',
  }
  return (
    <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
      <div className="mb-3 flex items-center justify-between">
        <span className="text-xs font-medium text-slate-400">{title}</span>
        <span className={`rounded-lg border p-2 ${colors[accent]}`}>
          <Icon className="h-4 w-4" />
        </span>
      </div>
      <div className="flex items-baseline gap-1.5">
        <span className="text-2xl font-bold text-white">{value}</span>
        {unit && <span className="text-xs text-slate-400">{unit}</span>}
      </div>
    </div>
  )
}

export default function Dashboard() {
  const { activeVehicleId } = useAuth()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(false)

  const load = () => {
    if (!activeVehicleId) return
    setLoading(true)
    api
      .get(`/vehicles/${activeVehicleId}/dashboard/`)
      .then((res) => setData(res.data))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load()
  }, [activeVehicleId])

  if (!activeVehicleId) {
    return <div className="text-sm text-slate-400">Add a vehicle in Vehicles &amp; Sim to view intelligence metrics.</div>
  }
  if (loading || !data) {
    return <div className="text-sm text-cyan-400">Loading AI dashboard...</div>
  }

  const { kpis, history, vehicle } = data
  const chartData = history.map((r, i) => ({
    t: `#${i + 1}`,
    soc: r.soc_pct,
    temp: r.battery_temp_c,
    motor: r.motor_temp_c,
  }))
  const statusAccent = kpis.vehicle_status === 'CRITICAL' ? 'red' : kpis.vehicle_status === 'WARNING' ? 'amber' : 'green'

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">{vehicle.name}</h1>
          <p className="text-xs text-slate-400">
            {vehicle.manufacturer} {vehicle.model} · {vehicle.battery_capacity_kwh} kWh · {vehicle.registration_no}
          </p>
        </div>
        <button
          onClick={load}
          className="rounded-xl border border-cyan-500/30 bg-cyan-500/10 px-4 py-2 text-xs font-semibold text-cyan-300 hover:bg-cyan-500/20"
        >
          Refresh Telemetry
        </button>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
        <KpiCard title="Battery SOC" value={kpis.soc_pct} unit="%" icon={BatteryCharging} accent="cyan" />
        <KpiCard title="Predicted SOH" value={kpis.soh_pct} unit="%" icon={Activity} accent="green" />
        <KpiCard title="Est. Range" value={kpis.estimated_range_km} unit="km" icon={Gauge} accent="cyan" />
        <KpiCard title="Consumption" value={kpis.energy_consumption_kwh_km} unit="kWh/km" icon={Zap} accent="purple" />
        <KpiCard title="AI Score" value={kpis.ai_intelligence_score} unit="/100" icon={BrainCircuit} accent="purple" />
        <KpiCard title="Vehicle Status" value={kpis.vehicle_status} icon={Flame} accent={statusAccent} />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
          <h2 className="mb-4 text-sm font-semibold text-white">Battery State of Charge (%) Trend</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData}>
                <defs>
                  <linearGradient id="socGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#06B6D4" stopOpacity={0.35} />
                    <stop offset="95%" stopColor="#06B6D4" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="t" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} domain={[0, 100]} />
                <Tooltip contentStyle={{ backgroundColor: '#0F172A', border: '1px solid #334155', borderRadius: 12 }} />
                <Area type="monotone" dataKey="soc" stroke="#06B6D4" fillOpacity={1} fill="url(#socGrad)" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-[#0F172A] p-5">
          <h2 className="mb-4 text-sm font-semibold text-white">Thermal Telemetry (Battery vs Motor °C)</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="t" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: '#0F172A', border: '1px solid #334155', borderRadius: 12 }} />
                <Area type="monotone" dataKey="temp" name="Battery °C" stroke="#8B5CF6" fill="#8B5CF6" fillOpacity={0.18} strokeWidth={2} />
                <Area type="monotone" dataKey="motor" name="Motor °C" stroke="#F59E0B" fill="#F59E0B" fillOpacity={0.12} strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  )
}
