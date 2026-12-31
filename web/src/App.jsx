import React from 'react'
import { HashRouter, Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import { AuthProvider, useAuth } from './context/AuthContext'
import AIAssistant from './pages/AIAssistant'
import Battery from './pages/Battery'
import Charging from './pages/Charging'
import Dashboard from './pages/Dashboard'
import DigitalTwin from './pages/DigitalTwin'
import DriverAnalytics from './pages/DriverAnalytics'
import Journey from './pages/Journey'
import Login from './pages/Login'
import Maintenance from './pages/Maintenance'
import Register from './pages/Register'
import Sustainability from './pages/Sustainability'
import Vehicles from './pages/Vehicles'

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()
  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#070B14] text-cyan-400">
        Loading VoltAI Intelligence OS...
      </div>
    )
  }
  return user ? children : <Navigate to="/login" replace />
}

export default function App() {
  return (
    <AuthProvider>
      <HashRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            <Route index element={<Navigate to="/dashboard" replace />} />
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="battery" element={<Battery />} />
            <Route path="digital-twin" element={<DigitalTwin />} />
            <Route path="charging" element={<Charging />} />
            <Route path="journey" element={<Journey />} />
            <Route path="maintenance" element={<Maintenance />} />
            <Route path="driver" element={<DriverAnalytics />} />
            <Route path="assistant" element={<AIAssistant />} />
            <Route path="sustainability" element={<Sustainability />} />
            <Route path="vehicles" element={<Vehicles />} />
          </Route>
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </HashRouter>
    </AuthProvider>
  )
}
