import axios from 'axios'
import { backendStatus } from './backendStatus'

export const API_BASE_URL = (import.meta.env.VITE_API_URL || '/api').replace(/\/+$/, '')

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => {
    backendStatus.online = true
    return response
  },
  (error) => {
    // Tidak ada response sama sekali = backend mati / tidak terjangkau
    if (!error.response) {
      backendStatus.online = false
    }
    const status = error.response?.status
    const url = error.config?.url || ''
    const isAuthRoute = url.includes('/auth/login') || url.includes('/auth/register')

    if ((status === 401 || status === 403) && !isAuthRoute) {
      localStorage.removeItem('token')
      localStorage.removeItem('isLoggedIn')
      localStorage.removeItem('user')
      localStorage.removeItem('userRole')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export function proxyImageUrl(url) {
  if (!url || url.startsWith('data:') || url.startsWith('blob:')) return url
  return `${API_BASE_URL}/proxy-image?url=${encodeURIComponent(url)}`
}

export default api

export async function downloadExcel(searchId, filename) {
  const token = localStorage.getItem('token')
  const response = await fetch(`${API_BASE_URL}/export/${searchId}`, {
    headers: {
      'Authorization': `Bearer ${token}`,
    },
  })
  if (!response.ok) {
    throw new Error('Gagal mengunduh file')
  }
  const blob = await response.blob()
  const url = window.URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename || 'MarketRadar.xlsx'
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  window.URL.revokeObjectURL(url)
}
