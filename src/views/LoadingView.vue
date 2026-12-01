<template>
  <div class="min-h-screen flex flex-col bg-bg-main">
    <AppHeader />

    <main class="flex-1 flex flex-col items-center justify-center px-4">
      <div class="inline-flex items-center gap-2 px-4 py-2 rounded-full text-sm font-medium mb-8"
        :class="crawlError ? 'bg-red-50 text-red-700 border border-red-200' : partialWarning ? 'bg-amber-50 text-amber-800 border border-amber-200' : 'bg-accent-lighter text-accent'">
        <svg v-if="!crawlError && !partialWarning" class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
        <svg v-else class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
        </svg>
        {{ crawlError ? 'Crawling Gagal / Dibatasi' : partialWarning ? 'Sebagian Marketplace Dibatasi' : 'Inisialisasi Sistem Analisis' }}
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
        <p class="text-text-secondary mb-6">{{ currentSubstatus }}</p>

        <!-- Notifikasi jelas saat crawling gagal / terblokir -->
        <div v-if="crawlError" class="mb-8 rounded-xl border border-red-200 bg-red-50 p-4 text-left">
          <p class="text-sm font-semibold text-red-800 mb-1">Tidak dapat mengambil data dari marketplace</p>
          <p class="text-xs text-red-700 leading-relaxed mb-4">{{ crawlError }}</p>
          <div class="flex flex-wrap items-center gap-3">
            <button
              v-if="mp !== 'tokopedia'"
              @click="retryWithTokopedia"
              class="px-4 py-2 bg-accent hover:bg-accent-hover text-white text-xs font-semibold rounded-lg transition-all"
            >
              Coba Lagi via Tokopedia
            </button>
            <button
              @click="router.push('/')"
              class="px-4 py-2 bg-white border border-red-200 hover:bg-red-100 text-red-700 text-xs font-semibold rounded-lg transition-all"
            >
              Kembali ke Beranda
            </button>
          </div>
        </div>

        <!-- Notifikasi peringatan saat salah satu marketplace diblokir (mis. Shopee 403 di mode all) -->
        <div v-else-if="partialWarning" class="mb-8 rounded-xl border border-amber-200 bg-amber-50 p-4 text-left">
          <p class="text-sm font-semibold text-amber-800 mb-1">Peringatan Sumber Marketplace</p>
          <p class="text-xs text-amber-700 leading-relaxed">{{ partialWarning }}</p>
        </div>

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
const crawlError = ref('')
const partialWarning = ref('')

const mp = ref(searchStore.currentSearch?.marketplace || 'tokopedia')
const isAll = ref(mp.value === 'all')

const buildPlatforms = (targetMp) => (
  targetMp === 'all' ? [
    { name: 'Tokopedia', label: 'Scraping', status: 'pending' },
    { name: 'Shopee', label: 'Scraping', status: 'pending' },
    { name: 'Proses', label: 'Analisis', status: 'pending' },
    { name: 'Dashboard', label: 'Menyiapkan', status: 'pending' }
  ] : [
    { name: targetMp === 'shopee' ? 'Shopee' : 'Tokopedia', label: 'Scraping', status: 'pending' },
    { name: 'Proses', label: 'Analisis', status: 'pending' },
    { name: 'Dashboard', label: 'Menyiapkan', status: 'pending' }
  ]
)

const platforms = ref(buildPlatforms(mp.value))

let animInterval = null

const runCrawl = async (targetMp) => {
  const keyword = searchStore.currentSearch?.keyword
  if (!keyword) {
    router.push('/')
    return
  }

  mp.value = targetMp
  isAll.value = targetMp === 'all'
  platforms.value = buildPlatforms(targetMp)
  crawlError.value = ''
  partialWarning.value = ''
  progress.value = 15

  const mpLabel = isAll.value ? 'Tokopedia & Shopee' : (targetMp === 'shopee' ? 'Shopee' : 'Tokopedia')
  platforms.value[0].status = 'active'
  currentStatus.value = `Scraping ${mpLabel} untuk "${keyword}"...`
  currentSubstatus.value = targetMp === 'tokopedia'
    ? 'Mengambil data real-time dari Tokopedia (~10 detik)'
    : 'Sedang mengambil data real-time dari marketplace (~15–30 detik)'

  let searchData = null
  let requestError = ''
  try {
    searchData = await searchStore.search(
      keyword,
      searchStore.currentSearch?.sort_by || 'default',
      searchStore.currentSearch?.product_limit || 10,
      searchStore.currentSearch?.review_limit || 10,
      targetMp
    )
  } catch (e) {
    requestError = e.response?.data?.detail || e.message || 'Gagal terhubung ke server backend.'
    console.error('[Loading] Search error:', e)
  }

  const productCount = searchData?.products?.length || 0
  const errMsg = searchData?.scraper_error || requestError || ''

  if (productCount === 0) {
    progress.value = 100
    platforms.value[0].status = 'pending'
    currentStatus.value = `Gagal mengambil data "${keyword}"`
    currentSubstatus.value = `${mpLabel} tidak mengembalikan produk atau sedang membatasi akses.`
    crawlError.value = errMsg || 'Marketplace tidak merespons atau kata kunci tidak memiliki produk.'
    return
  }

  platforms.value[0].status = 'done'
  if (isAll.value && platforms.value.length > 3) {
    platforms.value[1].status = 'done'
    platforms.value[2].status = 'active'
  } else {
    platforms.value[1].status = 'active'
  }

  if (errMsg) {
    partialWarning.value = errMsg
    currentStatus.value = 'Sebagian data berhasil diambil'
    currentSubstatus.value = 'Menampilkan data marketplace yang berhasil masuk...'
  } else {
    currentStatus.value = 'Data berhasil diambil!'
    currentSubstatus.value = 'Memproses data produk...'
  }
  progress.value = 60

  await new Promise(r => setTimeout(r, errMsg ? 1400 : 800))

  const apifyIdx = isAll.value ? 2 : 1
  const dashIdx = isAll.value ? 3 : 2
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
  router.push('/dashboard')
}

const retryWithTokopedia = () => {
  if (!searchStore.currentSearch) return
  searchStore.setCurrentSearch({
    ...searchStore.currentSearch,
    marketplace: 'tokopedia',
  })
  runCrawl('tokopedia')
}

onMounted(() => {
  runCrawl(mp.value)
})

onUnmounted(() => {
  if (animInterval) clearInterval(animInterval)
})
</script>
