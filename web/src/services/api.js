import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('ev_access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (res) => res,
  async (error) => {
    const original = error.config
    if (error.response?.status === 401 && !original?._retry && localStorage.getItem('ev_refresh_token')) {
      original._retry = true
      try {
        const refresh = localStorage.getItem('ev_refresh_token')
        const { data } = await axios.post(`${API_BASE_URL}/auth/refresh/`, { refresh })
        localStorage.setItem('ev_access_token', data.access)
        if (data.refresh) localStorage.setItem('ev_refresh_token', data.refresh)
        original.headers.Authorization = `Bearer ${data.access}`
        return api(original)
      } catch {
        localStorage.removeItem('ev_access_token')
        localStorage.removeItem('ev_refresh_token')
        window.location.href = '#/login'
      }
    }
    return Promise.reject(error)
  }
)

export default api
