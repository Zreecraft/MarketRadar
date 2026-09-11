<template>
  <div class="min-h-screen bg-gradient-to-br from-[#F8F9FA] via-white to-[#E8F5F3] flex flex-col">
    <!-- Header -->
    <header class="p-6">
      <router-link to="/" class="flex items-center gap-2.5 w-fit">
        <div class="w-9 h-9 bg-accent rounded-xl flex items-center justify-center relative overflow-hidden">
          <div class="w-4 h-4 border-2 border-white rounded-full"></div>
          <div class="absolute inset-0 flex items-center justify-center">
            <div class="w-2 h-2 bg-white rounded-full"></div>
          </div>
        </div>
        <span class="text-primary font-bold text-xl tracking-tight">MarketRadar</span>
      </router-link>
      <p class="text-right text-xs text-text-secondary mt-1 mr-4">Secure Gateway</p>
    </header>

    <!-- Main Content -->
    <main class="flex-1 flex items-center justify-center px-4 py-8">
      <div class="w-full max-w-md animate-fade-in">
        <!-- Login Card -->
        <div class="bg-bg-card rounded-2xl shadow-card p-8 md:p-10 border border-border-light">
          <!-- Status Badge -->
          <div class="inline-flex items-center gap-2 bg-accent-lighter px-3 py-1.5 rounded-full text-xs text-accent font-medium mb-6">
            <span class="w-2 h-2 bg-accent rounded-full animate-pulse"></span>
            Market Intelligence Engine v4.2
          </div>

          <!-- Heading -->
          <h1 class="text-2xl font-bold text-primary mb-2">Masuk ke MarketRadar</h1>
          <p class="text-text-secondary text-sm mb-8 leading-relaxed">
            Akses dasbor analitik, tren pasar real-time, dan riwayat pencarian Anda.
          </p>

          <!-- Form -->
          <form @submit.prevent="handleLogin" class="space-y-5">
            <!-- Email Field -->
            <div>
              <div class="flex justify-between items-center mb-2">
                <label class="text-sm font-medium text-primary">Email Bisnis</label>
                <span class="text-xs text-text-secondary">Domain Perusahaan</span>
              </div>
              <div class="relative">
                <div class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none">
                  <svg class="w-5 h-5 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M21.75 6.75v10.5a2.25 2.25 0 01-2.25 2.25h-15a2.25 2.25 0 01-2.25-2.25V6.75m19.5 0A2.25 2.25 0 0019.5 4.5h-15a2.25 2.25 0 00-2.25 2.25m19.5 0v.243a2.25 2.25 0 01-1.07 1.916l-7.5 4.615a2.25 2.25 0 01-2.36 0L3.32 8.91a2.25 2.25 0 01-1.07-1.916V6.75" />
                  </svg>
                </div>
                <input
                  v-model="email"
                  type="email"
                  placeholder="nama@perusahaan.com"
                  class="block w-full pl-11 pr-4 py-3 bg-[#F8F9FA] border border-border-color rounded-xl text-sm text-primary placeholder-text-muted focus:ring-2 focus:ring-accent focus:border-accent focus:bg-white transition-all outline-none"
                  required
                />
              </div>
            </div>

            <!-- Password Field -->
            <div>
              <label class="block text-sm font-medium text-primary mb-2">Kata Sandi</label>
              <div class="relative">
                <div class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none">
                  <svg class="w-5 h-5 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M16.5 10.5V6.75a4.5 4.5 0 10-9 0v3.75m-.75 11.25h10.5a2.25 2.25 0 002.25-2.25v-6.75a2.25 2.25 0 00-2.25-2.25H6.75a2.25 2.25 0 00-2.25 2.25v6.75a2.25 2.25 0 002.25 2.25z" />
                  </svg>
                </div>
                <input
                  v-model="password"
                  :type="showPassword ? 'text' : 'password'"
                  placeholder="••••••••"
                  class="block w-full pl-11 pr-12 py-3 bg-[#F8F9FA] border border-border-color rounded-xl text-sm text-primary placeholder-text-muted focus:ring-2 focus:ring-accent focus:border-accent focus:bg-white transition-all outline-none"
                  required
                />
                <button
                  type="button"
                  @click="showPassword = !showPassword"
                  class="absolute inset-y-0 right-0 pr-3.5 flex items-center text-text-muted hover:text-primary transition-colors"
                >
                  <svg v-if="!showPassword" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M2.036 12.322a1.012 1.012 0 010-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178z" />
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                  </svg>
                  <svg v-else class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M3.98 8.223A10.477 10.477 0 001.934 12C3.226 16.338 7.244 19.5 12 19.5c.993 0 1.953-.138 2.863-.395M6.228 6.228A10.45 10.45 0 0112 4.5c4.756 0 8.773 3.162 10.065 7.498a10.523 10.523 0 01-4.293 5.774M6.228 6.228L3 3m3.228 3.228l3.65 3.65m7.894 7.894L21 21m-3.228-3.228l-3.65-3.65m0 0a3 3 0 10-4.243-4.243m4.242 4.242L9.88 9.88" />
                  </svg>
                </button>
              </div>
            </div>

            <!-- Remember Me & Forgot Password -->
            <div class="flex items-center justify-between pt-1">
              <label class="flex items-center gap-2.5 cursor-pointer group">
                <input 
                  type="checkbox" 
                  v-model="rememberMe" 
                  class="w-4 h-4 rounded border-border-color text-accent focus:ring-accent transition-colors cursor-pointer"
                />
                <span class="text-sm text-text-secondary group-hover:text-primary transition-colors">Ingat Saya</span>
              </label>
              <a href="#" class="text-sm text-accent hover:text-accent-hover font-medium transition-colors">
                Lupa Kata Sandi?
              </a>
            </div>

            <!-- Submit Button -->
            <button
              type="submit"
              :disabled="isLoading"
              class="w-full bg-accent hover:bg-accent-hover text-white font-semibold py-3.5 px-4 rounded-xl transition-all flex items-center justify-center gap-2 disabled:opacity-60 disabled:cursor-not-allowed mt-2 shadow-sm hover:shadow-md"
            >
              <span v-if="!isLoading" class="flex items-center gap-2">
                Masuk ke Dasbor
                <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
                </svg>
              </span>
              <span v-else class="flex items-center gap-2">
                <svg class="animate-spin w-5 h-5" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Memproses...
              </span>
            </button>
          </form>

          <!-- Divider -->
          <div class="relative my-8">
            <div class="absolute inset-0 flex items-center">
              <div class="w-full border-t border-border-color"></div>
            </div>
            <div class="relative flex justify-center text-sm">
              <span class="px-4 bg-bg-card text-text-secondary text-xs uppercase tracking-wider font-medium">atau masuk dengan</span>
            </div>
          </div>

          <!-- Social Login -->
          <button
            type="button"
            class="w-full bg-white border border-border-color text-primary font-medium py-3 px-4 rounded-xl hover:bg-[#F8F9FA] hover:border-border-color transition-all flex items-center justify-center gap-3 shadow-sm"
          >
            <svg class="w-5 h-5" viewBox="0 0 24 24">
              <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
              <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
              <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
              <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
            </svg>
            Google Workspace / SSO
          </button>

          <!-- Register Link -->
          <p class="text-center text-sm text-text-secondary mt-8">
            Belum memiliki akun? 
            <router-link to="/register" class="text-accent hover:text-accent-hover font-semibold transition-colors">
              Daftar Gratis
            </router-link>
          </p>
        </div>

        <!-- Footer Security Badge -->
        <div class="mt-6 text-center">
          <p class="text-xs text-text-muted flex items-center justify-center gap-1.5">
            <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
            </svg>
            256-bit SSL Encrypted • Standar Keamanan Data Enterprise
          </p>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const email = ref('')
const password = ref('')
const rememberMe = ref(false)
const showPassword = ref(false)
const isLoading = ref(false)

const handleLogin = async () => {
  if (!email.value || !password.value) return
  
  isLoading.value = true
  
  // Simulasi API call
  await new Promise(resolve => setTimeout(resolve, 1500))
  
  authStore.login({ email: email.value, name: 'MarketRadar User' })
  isLoading.value = false
  router.push('/')
}
</script>
