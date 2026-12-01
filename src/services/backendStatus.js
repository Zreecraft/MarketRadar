import { reactive } from 'vue'
import axios from 'axios'

const API_BASE_URL = (import.meta.env.VITE_API_URL || '/api').replace(/\/+$/, '')

/**
 * Status koneksi ke backend (shared object, bukan Pinia store agar bebas circular import).
 * Di-update otomatis oleh interceptor di services/api.js:
 *  - response sukses        -> online: true
 *  - error tanpa response   -> online: false (network error / backend mati)
 */
export const backendStatus = reactive({
  online: true,
  lastChecked: null,
})

/** Ping /api/health untuk cek backend secara aktif. */
export async function checkBackend() {
  try {
    await axios.get(`${API_BASE_URL}/health`, { timeout: 5000 })
    backendStatus.online = true
  } catch {
    backendStatus.online = false
  } finally {
    backendStatus.lastChecked = Date.now()
  }
  return backendStatus.online
}
