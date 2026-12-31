import React, { createContext, useContext, useEffect, useState } from 'react'
import api from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [vehicles, setVehicles] = useState([])
  const [activeVehicleId, setActiveVehicleId] = useState(localStorage.getItem('ev_active_vehicle') || '')
  const [loading, setLoading] = useState(true)

  const refreshVehicles = async () => {
    try {
      const { data } = await api.get('/vehicles/')
      const list = data.results || data
      setVehicles(list)
      if (list.length > 0 && !list.some((v) => v.id === activeVehicleId)) {
        setActiveVehicleId(list[0].id)
        localStorage.setItem('ev_active_vehicle', list[0].id)
      }
    } catch {
      setVehicles([])
    }
  }

  useEffect(() => {
    const token = localStorage.getItem('ev_access_token')
    if (!token) {
      setLoading(false)
      return
    }
    api
      .get('/auth/me/')
      .then(async ({ data }) => {
        setUser(data)
        await refreshVehicles()
      })
      .catch(() => {
        localStorage.removeItem('ev_access_token')
        localStorage.removeItem('ev_refresh_token')
      })
      .finally(() => setLoading(false))
  }, [])

  const login = async (email, password) => {
    const { data } = await api.post('/auth/login/', { email, password })
    localStorage.setItem('ev_access_token', data.access)
    localStorage.setItem('ev_refresh_token', data.refresh)
    const me = await api.get('/auth/me/')
    setUser(me.data)
    await refreshVehicles()
  }

  const register = async (payload) => {
    const { data } = await api.post('/auth/register/', payload)
    localStorage.setItem('ev_access_token', data.access)
    localStorage.setItem('ev_refresh_token', data.refresh)
    setUser(data.user)
    await refreshVehicles()
  }

  const logout = () => {
    localStorage.removeItem('ev_access_token')
    localStorage.removeItem('ev_refresh_token')
    localStorage.removeItem('ev_active_vehicle')
    setUser(null)
    setVehicles([])
    setActiveVehicleId('')
  }

  const selectVehicle = (id) => {
    setActiveVehicleId(id)
    localStorage.setItem('ev_active_vehicle', id)
  }

  return (
    <AuthContext.Provider
      value={{ user, vehicles, activeVehicleId, selectVehicle, refreshVehicles, login, register, logout, loading }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
