import React from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import {
  Activity,
  BatteryCharging,
  Bot,
  Car,
  Gauge,
  Leaf,
  LogOut,
  MapPin,
  ShieldAlert,
  Sparkles,
  Wrench,
  Zap,
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'

const NAV_ITEMS = [
  { to: '/dashboard', label: 'AI Dashboard', icon: Gauge },
  { to: '/battery', label: 'Battery Intel', icon: BatteryCharging },
  { to: '/digital-twin', label: 'Digital Twin', icon: Sparkles },
  { to: '/charging', label: 'Smart Charging', icon: Zap },
  { to: '/journey', label: 'Journey Planner', icon: MapPin },
  { to: '/maintenance', label: 'Maintenance', icon: Wrench },
  { to: '/driver', label: 'Driver Analytics', icon: Activity },
  { to: '/assistant', label: 'AI Assistant', icon: Bot },
  { to: '/sustainability', label: 'Sustainability', icon: Leaf },
  { to: '/vehicles', label: 'Vehicles & Sim', icon: Car },
]

export default function Layout() {
  const { user, vehicles, activeVehicleId, selectVehicle, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div className="flex min-h-screen bg-[#070B14] text-slate-100">
      <aside className="hidden w-64 shrink-0 border-r border-slate-800/80 bg-[#0B1120] p-4 md:flex md:flex-col">
        <div className="mb-6 flex items-center gap-2.5 px-2">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-cyan-500 to-violet-600 shadow-lg shadow-cyan-500/20">
            <Zap className="h-5 w-5 text-white" />
          </div>
          <div>
            <div className="text-sm font-bold tracking-wide text-white">VoltAI EV</div>
            <div className="text-[10px] font-medium uppercase tracking-widest text-cyan-400">
              Intelligence OS
            </div>
          </div>
        </div>

        <nav className="flex-1 space-y-1">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
                  isActive
                    ? 'bg-cyan-500/15 text-cyan-300 ring-1 ring-cyan-500/30'
                    : 'text-slate-400 hover:bg-slate-800/60 hover:text-slate-100'
                }`
              }
            >
              <Icon className="h-4 w-4" />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="mt-4 rounded-xl border border-slate-800 bg-slate-900/60 p-3">
          <div className="truncate text-xs font-semibold text-white">{user?.full_name}</div>
          <div className="mb-2 truncate text-[11px] text-slate-400">{user?.role}</div>
          <button
            onClick={handleLogout}
            className="flex w-full items-center justify-center gap-2 rounded-lg bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-300 hover:bg-rose-500/20 hover:text-rose-300"
          >
            <LogOut className="h-3.5 w-3.5" /> Sign Out
          </button>
        </div>
      </aside>

      <div className="flex flex-1 flex-col overflow-hidden">
        <header className="flex items-center justify-between border-b border-slate-800/80 bg-[#0B1120]/80 px-6 py-3 backdrop-blur">
          <div className="flex items-center gap-3">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-violet-500/15 px-2.5 py-1 text-[11px] font-medium text-violet-300 ring-1 ring-violet-500/30">
              <ShieldAlert className="h-3 w-3" /> Prototype ML &amp; Simulated Telemetry
            </span>
          </div>
          <div className="flex items-center gap-3">
            {vehicles.length > 0 && (
              <select
                value={activeVehicleId}
                onChange={(e) => selectVehicle(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-100 focus:border-cyan-500 focus:outline-none"
              >
                {vehicles.map((v) => (
                  <option key={v.id} value={v.id}>
                    {v.name} ({v.registration_no})
                  </option>
                ))}
              </select>
            )}
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
