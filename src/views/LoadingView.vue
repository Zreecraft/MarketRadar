<template>
  <div class="min-h-screen flex flex-col bg-bg-main">
    <AppHeader />

    <main class="flex-1 flex flex-col items-center justify-center px-4">
      <div class="inline-flex items-center gap-2 bg-accent-lighter px-4 py-2 rounded-full text-sm text-accent font-medium mb-8">
        <svg class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
        Inisialisasi Sistem Analisis
      </div>

      <div class="text-center max-w-lg">
        <div class="relative w-32 h-32 mx-auto mb-10">
          <div class="absolute inset-0 border-4 border-accent/20 rounded-full"></div>
          <div class="absolute inset-2 border-4 border-accent/40 rounded-full animate-radar-pulse"></div>
          <div class="absolute inset-4 border-4 border-accent/60 rounded-full"></div>
          <div class="absolute inset-0 flex items-center justify-center">
            <div class="w-6 h-6 bg-accent rounded-full animate-pulse"></div>
          </div>
          <div class="absolute inset-0 rounded-full overflow-hidden">
            <div class="absolute inset-0 bg-gradient-to-r from-transparent via-accent/30 to-transparent animate-spin" style="animation-duration: 3s;"></div>
          </div>
        </div>

        <h2 class="text-2xl font-bold text-primary mb-3">{{ currentStatus }}</h2>
        <p class="text-text-secondary mb-8">{{ currentSubstatus }}</p>

        <div class="w-full max-w-md mx-auto mb-8">
          <div class="flex justify-between text-sm mb-2">
            <span class="text-accent font-medium">{{ progress }}%</span>
            <span class="text-text-muted">Harap tunggu sebentar</span>
          </div>
          <div class="h-2 bg-gray-200 rounded-full overflow-hidden">
            <div
              class="h-full bg-gradient-to-r from-accent to-accent-light rounded-full transition-all duration-500 ease-out"
              :style="{ width: `${progress}%` }"
            ></div>
          </div>
        </div>

        <div class="grid grid-cols-3 gap-4 max-w-sm mx-auto">
          <div
            v-for="(platform, index) in platforms"
            :key="platform.name"
            class="bg-bg-card rounded-xl p-4 border border-border-light"
          >
            <div class="w-10 h-10 mx-auto mb-2 rounded-full flex items-center justify-center"
              :class="platform.status === 'done' ? 'bg-accent-lighter' : platform.status === 'active' ? 'bg-accent animate-pulse' : 'bg-gray-100'"
            >
              <svg v-if="platform.status === 'done'" class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
              </svg>
              <svg v-else-if="platform.status === 'active'" class="w-5 h-5 text-white animate-spin" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              <svg v-else class="w-5 h-5 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <p class="text-xs font-medium" :class="platform.status === 'active' ? 'text-accent' : 'text-text-secondary'">
              {{ platform.label }}
            </p>
          </div>
        </div>
      </div>
    </main>

    <footer class="py-6 text-center text-xs text-text-muted border-t border-border-light bg-bg-card">
      <p>&copy; 2024 MarketRadar. All rights reserved.</p>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/layout/AppHeader.vue'
import { useSearchStore } from '../stores/search'

const router = useRouter()
const searchStore = useSearchStore()

const progress = ref(0)
const currentStatus = ref('Mengumpulkan data penjualan dari marketplace...')
const currentSubstatus = ref('Sistem sedang melakukan scraping data secara real-time')

const platforms = ref([
  { name: 'Tokopedia', label: 'Sinkronisasi', status: 'pending' },
  { name: 'Shopee', label: 'Pembersihan', status: 'pending' },
  { name: 'TikTok', label: 'Agregasi', status: 'pending' }
])

const statuses = [
  { progress: 15, status: 'Menginisialisasi koneksi ke marketplace...', platform: 0, platformStatus: 'active' },
  { progress: 30, status: 'Mengambil data 100 produk teratas...', platform: 0, platformStatus: 'active' },
  { progress: 45, status: 'Menghitung Sales Velocity per jam...', platform: 0, platformStatus: 'done' },
  { progress: 60, status: 'Membersihkan format data harga...', platform: 1, platformStatus: 'active' },
  { progress: 75, status: 'Menganalisis tren penjualan 24 jam...', platform: 1, platformStatus: 'done' },
  { progress: 90, status: 'Mengagregasi data dari TikTok Shop...', platform: 2, platformStatus: 'active' },
  { progress: 100, status: 'Selesai! Menyiapkan dashboard...', platform: 2, platformStatus: 'done' }
]

let statusIndex = 0
let interval
let searchResult = null

onMounted(async () => {
  const keyword = searchStore.currentSearch?.keyword
  if (!keyword) {
    router.push('/')
    return
  }

  try {
    const data = await searchStore.search(
      keyword,
      searchStore.currentSearch?.category || '',
      searchStore.currentSearch?.segment || ''
    )
    searchResult = { success: true, data }
  } catch (e) {
    console.error('Search error:', e)
    searchResult = { success: false, error: e }
  }

  interval = setInterval(() => {
    if (statusIndex < statuses.length) {
      const status = statuses[statusIndex]
      progress.value = status.progress
      currentStatus.value = status.status
      if (status.platform !== undefined) {
        platforms.value[status.platform].status = status.platformStatus
      }
      statusIndex++
    } else {
      clearInterval(interval)
      const waitAndNavigate = () => {
        if (searchResult) {
          if (searchResult.success) {
            router.push('/dashboard')
          } else {
            router.push('/history')
          }
        } else {
          setTimeout(waitAndNavigate, 500)
        }
      }
      waitAndNavigate()
    }
  }, 1500)
})

onUnmounted(() => {
  if (interval) clearInterval(interval)
})
</script>
