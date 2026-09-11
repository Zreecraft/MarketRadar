import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const isAuthenticated = ref(localStorage.getItem('isLoggedIn') === 'true')

  function login(userData) {
    user.value = userData || { name: 'User', email: 'user@marketradar.com' }
    isAuthenticated.value = true
    localStorage.setItem('isLoggedIn', 'true')
  }

  function logout() {
    user.value = null
    isAuthenticated.value = false
    localStorage.removeItem('isLoggedIn')
  }

  return { user, isAuthenticated, login, logout }
})
