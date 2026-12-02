import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../services/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || null)
  const isAuthenticated = ref(!!token.value)

  const savedUser = localStorage.getItem('user')
  if (savedUser && token.value) {
    try {
      user.value = JSON.parse(savedUser)
    } catch {
      user.value = null
    }
  }

  const userRole = computed(() => user.value?.role || 'user')
  const isAdmin = computed(() => userRole.value === 'admin')

  function _saveAuth(accessToken, userData) {
    token.value = accessToken
    user.value = userData
    isAuthenticated.value = true
    localStorage.setItem('token', accessToken)
    localStorage.setItem('isLoggedIn', 'true')
    localStorage.setItem('user', JSON.stringify(userData))
    localStorage.setItem('userRole', userData?.role || 'user')
  }

  async function login(email, password) {
    const res = await api.post('/auth/login', { email, password })
    _saveAuth(res.data.access_token, res.data.user)
    return res.data
  }

  async function register(email, name, password) {
    const res = await api.post('/auth/register', { email, name, password })
    _saveAuth(res.data.access_token, res.data.user)
    return res.data
  }

  async function getAuthConfig() {
    const res = await api.get('/auth/config')
    return res.data
  }

  async function loginWithGoogle(credential) {
    const res = await api.post('/auth/google', { credential })
    _saveAuth(res.data.access_token, res.data.user)
    return res.data
  }

  async function forgotPassword(email) {
    const res = await api.post('/auth/forgot-password', { email })
    return res.data
  }

  async function resetPassword(email, code, new_password) {
    const res = await api.post('/auth/reset-password', { email, code, new_password })
    return res.data
  }

  function setAuth(userData, userToken) {
    _saveAuth(userToken, userData)
  }

  function logout() {
    user.value = null
    token.value = null
    isAuthenticated.value = false
    localStorage.removeItem('token')
    localStorage.removeItem('isLoggedIn')
    localStorage.removeItem('user')
    localStorage.removeItem('userRole')
  }

  return {
    user,
    token,
    isAuthenticated,
    userRole,
    isAdmin,
    login,
    register,
    getAuthConfig,
    loginWithGoogle,
    forgotPassword,
    resetPassword,
    setAuth,
    logout,
  }
})
