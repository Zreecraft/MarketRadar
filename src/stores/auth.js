import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../services/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || null)
  const isAuthenticated = ref(!!token.value)

  async function login(email, password) {
    const res = await api.post('/auth/login', { email, password })
    token.value = res.data.access_token
    user.value = res.data.user
    isAuthenticated.value = true
    localStorage.setItem('token', token.value)
    localStorage.setItem('isLoggedIn', 'true')
    return res.data
  }

  async function register(email, name, password) {
    const res = await api.post('/auth/register', { email, name, password })
    token.value = res.data.access_token
    user.value = res.data.user
    isAuthenticated.value = true
    localStorage.setItem('token', token.value)
    localStorage.setItem('isLoggedIn', 'true')
    return res.data
  }

  function setAuth(userData, userToken) {
    user.value = userData
    token.value = userToken
    isAuthenticated.value = true
    localStorage.setItem('token', userToken)
    localStorage.setItem('isLoggedIn', 'true')
  }

  function logout() {
    user.value = null
    token.value = null
    isAuthenticated.value = false
    localStorage.removeItem('token')
    localStorage.removeItem('isLoggedIn')
  }

  return { user, token, isAuthenticated, login, register, setAuth, logout }
})
