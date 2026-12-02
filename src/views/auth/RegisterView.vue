<template>
  <div class="min-h-screen bg-gradient-to-br from-[#F8F9FA] via-white to-[#E8F5F3] flex flex-col">
    <header class="p-6">
      <router-link to="/" class="flex items-center gap-2.5 w-fit">
        <img src="../../assets/logo.svg" alt="MarketRadar" class="w-9 h-9 rounded-xl" />
        <span class="text-primary font-bold text-xl tracking-tight">MarketRadar</span>
      </router-link>
      <p class="text-right text-xs text-text-secondary mt-1 mr-4">Secure Gateway</p>
    </header>

    <main class="flex-1 flex items-center justify-center px-4 py-8">
      <div class="w-full max-w-md animate-fade-in">
        <div class="bg-bg-card rounded-2xl shadow-card p-8 md:p-10 border border-border-light">
          <div class="inline-flex items-center gap-2 bg-accent-lighter px-3 py-1.5 rounded-full text-xs text-accent font-medium mb-6">
            <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4M7.835 4.697a3.42 3.42 0 001.946-.806 3.42 3.42 0 014.438 0 3.42 3.42 0 001.946.806 3.42 3.42 0 013.138 3.138 3.42 3.42 0 00.806 1.946 3.42 3.42 0 010 4.438 3.42 3.42 0 00-.806 1.946 3.42 3.42 0 01-3.138 3.138 3.42 3.42 0 00-1.946.806 3.42 3.42 0 01-4.438 0 3.42 3.42 0 00-1.946-.806 3.42 3.42 0 01-3.138-3.138 3.42 3.42 0 00-.806-1.946 3.42 3.42 0 010-4.438 3.42 3.42 0 00.806-1.946 3.42 3.42 0 013.138-3.138z" />
            </svg>
            Uji Coba Gratis 14 Hari
          </div>

          <h1 class="text-2xl font-bold text-primary mb-2">Buat Akun MarketRadar</h1>
          <p class="text-text-secondary text-sm mb-8 leading-relaxed">
            Mulai pantau kecepatan penjualan dan riwayat kata kunci produk secara gratis.
          </p>

          <form @submit.prevent="handleRegister" class="space-y-5">
            <!-- Error Message -->
            <div v-if="errorMsg" class="bg-red-50 border border-red-200 text-red-700 text-sm px-4 py-3 rounded-xl flex items-center gap-2">
              <svg class="w-5 h-5 text-red-500 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
              </svg>
              {{ errorMsg }}
            </div>

            <div>
              <label class="block text-sm font-medium text-primary mb-2">Nama Lengkap</label>
              <div class="relative">
                <div class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none">
                  <svg class="w-5 h-5 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M15.75 6a3.75 3.75 0 11-7.5 0 3.75 3.75 0 017.5 0zM4.501 20.118a7.5 7.5 0 0114.998 0A17.933 17.933 0 0112 21.75c-2.676 0-5.216-.584-7.499-1.632z" />
                  </svg>
                </div>
                <input
                  v-model="fullName"
                  type="text"
                  placeholder="Masukkan nama lengkap Anda"
                  class="block w-full pl-11 pr-4 py-3 bg-[#F8F9FA] border border-border-color rounded-xl text-sm text-primary placeholder-text-muted focus:ring-2 focus:ring-accent focus:border-accent focus:bg-white transition-all outline-none"
                  required
                />
              </div>
            </div>

            <div>
              <label class="block text-sm font-medium text-primary mb-2">Email Bisnis</label>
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

            <div>
              <div class="flex justify-between items-center mb-2">
                <label class="text-sm font-medium text-primary">Kata Sandi</label>
                <span class="text-xs text-text-secondary">Min. 8 karakter</span>
              </div>
              <div class="relative">
                <div class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none">
                  <svg class="w-5 h-5 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M16.5 10.5V6.75a4.5 4.5 0 10-9 0v3.75m-.75 11.25h10.5a2.25 2.25 0 002.25-2.25v-6.75a2.25 2.25 0 00-2.25-2.25H6.75a2.25 2.25 0 00-2.25 2.25v6.75a2.25 2.25 0 002.25 2.25z" />
                  </svg>
                </div>
                <input
                  v-model="password"
                  :type="showPassword ? 'text' : 'password'"
                  placeholder="Minimal 8 karakter"
                  class="block w-full pl-11 pr-12 py-3 bg-[#F8F9FA] border border-border-color rounded-xl text-sm text-primary placeholder-text-muted focus:ring-2 focus:ring-accent focus:border-accent focus:bg-white transition-all outline-none"
                  required
                  minlength="8"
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

              <div class="mt-3 space-y-2">
                <div class="flex items-center justify-between">
                  <span class="text-xs font-medium" :class="passwordStrength.color">{{ passwordStrength.label }}</span>
                  <span class="text-xs text-text-secondary">{{ passwordStrength.criteria }} dari 4 kriteria</span>
                </div>
                <div class="flex gap-1.5">
                  <div
                    v-for="i in 4"
                    :key="i"
                    class="h-1 flex-1 rounded-full transition-colors"
                    :class="i <= passwordStrength.level ? passwordStrength.barColor : 'bg-gray-200'"
                  ></div>
                </div>
              </div>
            </div>

            <div class="pt-1">
              <label class="flex items-start gap-3 cursor-pointer group">
                <input 
                  type="checkbox" 
                  v-model="agreeTerms" 
                  class="w-4 h-4 mt-0.5 rounded border-border-color text-accent focus:ring-accent transition-colors cursor-pointer"
                  required
                />
                <span class="text-sm text-text-secondary group-hover:text-primary transition-colors leading-relaxed">
                  Saya menyetujui <button type="button" @click="legalModal = 'terms'" class="text-accent hover:text-accent-hover font-medium underline">Syarat & Ketentuan</button> serta <button type="button" @click="legalModal = 'privacy'" class="text-accent hover:text-accent-hover font-medium underline">Kebijakan Privasi</button> MarketRadar.
                </span>
              </label>
            </div>

            <button
              type="submit"
              :disabled="isLoading || !agreeTerms"
              class="w-full bg-accent hover:bg-accent-hover text-white font-semibold py-3.5 px-4 rounded-xl transition-all flex items-center justify-center gap-2 disabled:opacity-60 disabled:cursor-not-allowed mt-2 shadow-sm hover:shadow-md"
            >
              <span v-if="!isLoading" class="flex items-center gap-2">
                Daftar Sekarang
                <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7l5 5m0 0l-5 5m5-5H6" />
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

          <p class="text-center text-sm text-text-secondary mt-8">
            Sudah memiliki akun?
            <router-link to="/login" class="text-accent hover:text-accent-hover font-semibold transition-colors">
              Masuk di sini
            </router-link>
          </p>
        </div>

        <div class="mt-6 flex items-center justify-center gap-6 text-xs text-text-muted">
          <span class="flex items-center gap-1.5">
            <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z" />
            </svg>
            Tanpa kartu kredit
          </span>
          <span class="flex items-center gap-1.5">
            <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
            Akses instan 14 hari
          </span>
        </div>
      </div>
    </main>

    <!-- Modal Syarat & Ketentuan / Kebijakan Privasi -->
    <div v-if="legalModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div class="w-full max-w-lg bg-bg-card rounded-2xl border border-border-light shadow-2xl p-6 md:p-8 max-h-[80vh] flex flex-col">
        <div class="flex items-center justify-between mb-4">
          <h2 class="text-xl font-bold text-primary">
            {{ legalModal === 'terms' ? 'Syarat & Ketentuan MarketRadar' : 'Kebijakan Privasi MarketRadar' }}
          </h2>
          <button type="button" @click="legalModal = ''" class="text-text-muted hover:text-primary">
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
          </button>
        </div>
        <div class="overflow-y-auto text-sm text-text-secondary space-y-3 leading-relaxed pr-1">
          <template v-if="legalModal === 'terms'">
            <p>1. MarketRadar menyediakan layanan riset dan pemantauan tren produk e-commerce secara wajar sesuai batas kuota yang ditetapkan.</p>
            <p>2. Pengguna dilarang menyalahgunakan fitur pencarian otomatis atau melakukan permintaan berlebih yang mengganggu stabilitas layanan.</p>
            <p>3. Ketersediaan data dari marketplace pihak ketiga (seperti Tokopedia atau Shopee) bergantung pada kebijakan akses masing-masing platform.</p>
          </template>
          <template v-else>
            <p>1. MarketRadar menyimpan data akun (nama, email, dan kata sandi terenkripsi bcrypt) serta riwayat pencarian yang Anda buat untuk menampilkan dasbor dan laporan.</p>
            <p>2. Kata sandi Anda tidak pernah disimpan dalam bentuk teks biasa dan tidak dibagikan kepada pihak ketiga.</p>
            <p>3. Anda dapat menghapus riwayat pencarian kapan saja melalui halaman Arsip & Pusat Data.</p>
          </template>
        </div>
        <div class="mt-6 flex justify-end">
          <button type="button" @click="legalModal = ''" class="px-5 py-2 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-xl">Mengerti</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const fullName = ref('')
const email = ref('')
const password = ref('')
const showPassword = ref(false)
const agreeTerms = ref(false)
const isLoading = ref(false)
const errorMsg = ref('')
const legalModal = ref('')

const passwordStrength = computed(() => {
  const pwd = password.value
  let level = 0
  let criteria = 0
  if (pwd.length >= 8) { level++; criteria++ }
  if (/[A-Z]/.test(pwd)) { level++; criteria++ }
  if (/[0-9]/.test(pwd)) { level++; criteria++ }
  if (/[^A-Za-z0-9]/.test(pwd)) { level++; criteria++ }
  if (level === 0) return { level: 0, label: '', color: 'text-text-secondary', criteria: 0, barColor: 'bg-gray-200' }
  if (level <= 1) return { level, label: 'Lemah', color: 'text-danger', criteria, barColor: 'bg-danger' }
  if (level <= 2) return { level, label: 'Sedang', color: 'text-warning', criteria, barColor: 'bg-warning' }
  if (level <= 3) return { level, label: 'Kuat', color: 'text-accent', criteria, barColor: 'bg-accent' }
  return { level, label: 'Sangat Kuat', color: 'text-success', criteria, barColor: 'bg-success' }
})

const handleRegister = async () => {
  if (!fullName.value || !email.value || !password.value || !agreeTerms.value) return
  isLoading.value = true
  errorMsg.value = ''
  try {
    await authStore.register(email.value, fullName.value, password.value)
    router.push('/')
  } catch (e) {
    errorMsg.value = e.response?.data?.detail || 'Registrasi gagal. Coba lagi.'
  } finally {
    isLoading.value = false
  }
}
</script>
