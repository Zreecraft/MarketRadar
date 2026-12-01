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

    <footer class="pt-6 pb-[calc(1.5rem+env(safe-area-inset-bottom,0px))] text-center text-xs text-text-muted border-t border-border-light bg-bg-card">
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
const currentStatus = ref('Menghubungkan ke marketplace...')
const currentSubstatus = ref('Sedang mengambil data produk secara real-time')

const mp = searchStore.currentSearch?.marketplace || 'tokopedia'
const isAll = mp === 'all'

const platforms = ref(isAll ? [
  { name: 'Tokopedia', label: 'Scraping', status: 'pending' },
  { name: 'Shopee', label: 'Scraping', status: 'pending' },
  { name: 'Apify', label: 'Proses', status: 'pending' },
  { name: 'Dashboard', label: 'Menyiapkan', status: 'pending' }
] : [
  { name: mp === 'shopee' ? 'Shopee' : 'Tokopedia', label: 'Scraping', status: 'pending' },
  { name: 'Apify', label: 'Proses', status: 'pending' },
  { name: 'Dashboard', label: 'Menyiapkan', status: 'pending' }
])

let animInterval = null

onMounted(async () => {
  const keyword = searchStore.currentSearch?.keyword
  if (!keyword) {
    router.push('/')
    return
  }

  const mpLabel = isAll ? 'Tokopedia & Shopee' : (mp === 'shopee' ? 'Shopee' : 'Tokopedia')
  platforms.value[0].status = 'active'
  currentStatus.value = `Scraping ${mpLabel} untuk "${keyword}"...`
  currentSubstatus.value = mp === 'tokopedia'
    ? 'Mengambil data real-time dari Tokopedia (~10 detik)'
    : 'Sedang mengambil data real-time dari marketplace (~15–30 detik)'

  let searchData = null
  try {
    searchData = await searchStore.search(
      keyword,
      searchStore.currentSearch?.sort_by || 'default',
      searchStore.currentSearch?.product_limit || 10,
      searchStore.currentSearch?.review_limit || 10,
      mp
    )
  } catch (e) {
    console.error('[Loading] Search error:', e)
  }

  platforms.value[0].status = 'done'
  if (isAll && platforms.value.length > 3) {
    platforms.value[1].status = 'done'
    platforms.value[2].status = 'active'
  } else {
    platforms.value[1].status = 'active'
  }
  currentStatus.value = 'Data berhasil diambil!'
  currentSubstatus.value = 'Memproses data produk...'
  progress.value = 60

  await new Promise(r => setTimeout(r, 800))

  const apifyIdx = isAll ? 2 : 1
  const dashIdx = isAll ? 3 : 2
  platforms.value[apifyIdx].status = 'done'
  platforms.value[dashIdx].status = 'active'
  currentStatus.value = 'Menyiapkan Dashboard...'
  currentSubstatus.value = 'Data siap ditampilkan'
  progress.value = 90

  await new Promise(r => setTimeout(r, 600))

  progress.value = 100
  currentStatus.value = 'Selesai!'
  currentSubstatus.value = ''

  await new Promise(r => setTimeout(r, 400))

  if (searchData && searchData.products && searchData.products.length > 0) {
    console.log('[Loading] Navigasi ke dashboard dengan', searchData.products.length, 'produk')
    router.push('/dashboard')
  } else {
    console.warn('[Loading] Tidak ada produk, tetap ke dashboard')
    router.push('/dashboard')
  }
})

onUnmounted(() => {
  if (animInterval) clearInterval(animInterval)
})
</script>
