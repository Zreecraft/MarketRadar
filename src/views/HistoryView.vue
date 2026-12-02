<template>
  <div class="min-h-screen flex flex-col bg-bg-main">
    <AppHeader />

    <main class="flex-1 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8 flex flex-col">
      <div class="w-full flex-1" :class="filteredHistory.length <= 5 ? 'flex flex-col justify-center' : ''">
        <div class="mb-8">
          <h1 class="text-3xl font-bold text-primary mb-2">Arsip & Riwayat Analisis</h1>
          <p class="text-text-secondary">Pilih hasil pencarian sebelumnya untuk melihat kembali data tanpa crawling ulang.</p>
        </div>

        <div class="bg-bg-card rounded-xl border border-border-light p-4 mb-6 flex flex-col sm:flex-row gap-4">
          <div class="relative flex-1">
            <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
              <svg class="w-5 h-5 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>
            <input
              v-model="searchQuery"
              type="text"
              placeholder="Cari dalam riwayat..."
              class="block w-full pl-10 pr-20 py-2.5 bg-[#F8F9FA] border border-border-color rounded-lg text-sm text-primary placeholder-text-muted focus:ring-2 focus:ring-accent focus:border-accent focus:bg-white transition-all outline-none"
            />
          </div>
          <div class="flex gap-3">
            <select
              v-model="filterCategory"
              class="px-4 py-2.5 bg-[#F8F9FA] border border-border-color rounded-lg text-sm text-primary focus:ring-2 focus:ring-accent focus:border-accent outline-none cursor-pointer"
            >
              <option value="">Semua Kategori</option>
              <option value="elektronik">Elektronik</option>
              <option value="fashion">Fashion</option>
              <option value="kesehatan">Kesehatan</option>
            </select>
          </div>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
          <div class="bg-bg-card rounded-xl border border-border-light p-6">
            <div class="flex items-center justify-between mb-4">
              <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Total Riwayat</p>
              <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </div>
            </div>
            <p class="text-3xl font-bold text-primary">{{ filteredHistory.length }}</p>
            <p class="text-xs text-accent mt-1">Kata Kunci</p>
          </div>
          <div class="bg-bg-card rounded-xl border border-border-light p-6">
            <div class="flex items-center justify-between mb-4">
              <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Total Produk</p>
              <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
                </svg>
              </div>
            </div>
            <p class="text-3xl font-bold text-primary">{{ totalProducts }}</p>
            <p class="text-xs text-accent mt-1">Produk Tersimpan</p>
          </div>
          <div class="bg-bg-card rounded-xl border border-border-light p-6">
            <div class="flex items-center justify-between mb-4">
              <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Waktu Dihemat</p>
              <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
            </div>
            <p class="text-3xl font-bold text-primary">~{{ estimatedTimeSaved }}m</p>
            <p class="text-xs text-accent mt-1">Estimasi waktu hemat</p>
          </div>
        </div>

        <!-- Auto-Crawl Settings -->
        <div v-if="filteredHistory.length > 0" class="bg-bg-card rounded-xl border border-border-light p-6 mb-6">
          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-3">
            <div class="flex items-center gap-3">
              <label class="flex items-center gap-2 cursor-pointer">
                <input
                  type="checkbox"
                  :checked="allSelected"
                  @change="toggleSelectAll"
                  class="w-4 h-4 accent-accent rounded"
                />
                <span class="text-sm font-bold text-primary">Centang Semua</span>
              </label>
              <span class="text-xs text-text-muted">· {{ selectedIds.length }} dipilih</span>
            </div>
            <div class="flex items-center gap-2">
              <select
                v-model="syncMarketplace"
                class="px-3 py-1.5 bg-[#F8F9FA] border border-border-color rounded-lg text-xs text-primary focus:ring-2 focus:ring-accent outline-none cursor-pointer"
              >
                <option value="">Marketplace Tersimpan</option>
                <option value="tokopedia">Tokopedia</option>
                <option value="tiktok">TikTok Shop</option>
                <option value="all">Tokopedia & TikTok Shop</option>
                <option value="shopee" class="text-red-600 font-medium">🔴 Shopee (Tidak Bisa)</option>
              </select>
              <button
                @click="mergeSelected"
                :disabled="syncingAll || merging || selectedIds.length < 2"
                class="inline-flex items-center gap-2 px-4 py-1.5 bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold rounded-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <svg v-if="!merging" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 14v6m-3-3h6M6 10h2a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v2a2 2 0 002 2zm10 0h2a2 2 0 002-2V6a2 2 0 00-2-2h-2a2 2 0 00-2 2v2a2 2 0 002 2zM6 20h2a2 2 0 002-2v-2a2 2 0 00-2-2H6a2 2 0 00-2 2v2a2 2 0 002 2z" /></svg>
                <svg v-else class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path></svg>
                {{ merging ? 'Menggabungkan...' : 'Gabung' }}
              </button>
              <button
                @click="syncSelected"
                :disabled="syncingAll || merging || selectedIds.length === 0"
                class="inline-flex items-center gap-2 px-4 py-1.5 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <svg v-if="!syncingAll" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" /></svg>
                <svg v-else class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path></svg>
                {{ syncingAll ? `Syncing... (${syncProgress})` : 'Sync Dipilih' }}
              </button>
            </div>
          </div>
          <div v-if="syncResult" class="p-3 rounded-lg text-sm mt-2" :class="syncResult.success ? 'bg-accent-lighter text-accent' : 'bg-red-50 text-red-600'">
            {{ syncResult.message }}
          </div>
          <div class="flex items-center gap-2 mt-3">
            <span class="text-sm text-text-secondary">Jam:</span>
            <select
              v-model.number="crawlHour"
              class="border border-border-color rounded-lg px-3 py-1.5 text-sm text-primary bg-[#F8F9FA] focus:ring-2 focus:ring-accent outline-none cursor-pointer"
            >
              <option v-for="h in 24" :key="h-1" :value="h-1">
                {{ String(h-1).padStart(2, '0') }}:00
              </option>
            </select>
            <button
              @click="handleSaveAutoCrawl"
              :disabled="isSavingAutoCrawl"
              class="bg-white border border-border-color hover:bg-gray-50 text-text-secondary px-4 py-1.5 rounded-lg text-sm font-semibold transition-all disabled:opacity-50"
            >
              {{ isSavingAutoCrawl ? 'Menyimpan...' : 'Simpan Jam' }}
            </button>
          </div>
          <div v-if="isAutoSyncEnabled" class="flex items-center gap-2 text-xs text-text-secondary mt-2">
            <span class="w-2 h-2 bg-green-400 rounded-full animate-pulse"></span>
            Auto-sync aktif · Tiap jam {{ String(crawlHour).padStart(2, '0') }}:00
          </div>
          <p v-if="autoSyncSaved" class="text-xs text-green-600 mt-2">Pengaturan tersimpan!</p>
        </div>

        <div class="space-y-3">
          <div
            v-for="item in filteredHistory"
            :key="item.id"
            class="bg-bg-card rounded-xl border border-border-light p-5 hover:shadow-card-hover transition-all group"
          >
            <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
              <div class="flex-1">
                <div class="flex items-center gap-3 mb-1">
                  <label class="flex items-center gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      :checked="selectedIds.includes(item.id)"
                      @change="toggleSelection(item.id)"
                      class="w-4 h-4 accent-accent rounded"
                    />
                    <div class="w-2.5 h-2.5 bg-accent rounded-full"></div>
                  </label>
                  <h3 class="text-lg font-bold text-primary">{{ item.keyword }}</h3>
                  <span
                    v-if="item.marketplace === 'shopee'"
                    class="px-2 py-0.5 bg-red-50 text-red-600 text-xs font-medium rounded-full border border-red-200"
                  >
                    Shopee (Tidak Bisa)
                  </span>
                  <span
                    v-else-if="item.marketplace === 'tiktok'"
                    class="px-2 py-0.5 bg-pink-50 text-pink-600 text-xs font-medium rounded-full border border-pink-200"
                  >
                    TikTok Shop
                  </span>
                  <span
                    v-else-if="item.marketplace === 'all'"
                    class="px-2 py-0.5 bg-blue-50 text-blue-600 text-xs font-medium rounded-full border border-blue-200"
                  >
                    Tokopedia + TikTok
                  </span>
                  <span
                    v-else
                    class="px-2 py-0.5 bg-teal-50 text-teal-600 text-xs font-medium rounded-full border border-teal-200"
                  >
                    Tokopedia
                  </span>
                  <span
                    v-if="getAutoCrawlStatus(item.id)"
                    class="px-2 py-0.5 bg-green-50 text-green-600 text-xs font-medium rounded-full"
                  >
                    Auto
                  </span>
                </div>
                <p class="text-sm text-text-secondary mb-2 ml-9">{{ item.category || 'Semua Kategori' }}</p>
                <div class="flex flex-wrap items-center gap-4 text-xs text-text-muted ml-9">
                  <span>{{ item.product_count || 0 }} Produk</span>
                  <span>{{ formatDate(item.created_at) }}</span>
                </div>
                <div class="flex flex-wrap items-center gap-3 text-xs ml-9 mt-2">
                  <span class="inline-flex items-center gap-1.5 px-2.5 py-1 bg-green-50 text-green-700 font-semibold rounded-lg border border-green-100">
                    Rp {{ formatPrice(item.avg_price) }}
                    <span class="font-normal text-green-600">Rata-rata Harga</span>
                  </span>
                  <span class="inline-flex items-center gap-1.5 px-2.5 py-1 bg-orange-50 text-orange-700 font-semibold rounded-lg border border-orange-100">
                    {{ formatAvgSales(item) }} terjual
                    <span class="font-normal text-orange-600">Rata-rata Penjualan</span>
                  </span>
                </div>
              </div>
              <div class="flex items-center gap-3 ml-9 lg:ml-0">
                <button
                  @click="deleteHistory(item.id)"
                  class="px-3 py-1.5 text-xs text-danger hover:bg-red-50 rounded-lg transition-colors"
                >
                  Hapus
                </button>
                <button
                  @click="openAnalysis(item)"
                  class="px-5 py-2 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-lg transition-all flex items-center gap-2 shadow-sm hover:shadow-md"
                >
                  Buka Analisis
                  <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
                  </svg>
                </button>
              </div>
            </div>
          </div>

          <!-- Backend tidak terhubung / fetch gagal: jangan menampilkan "Belum Ada Riwayat" yang menipu -->
          <div v-if="searchStore.historyError" class="bg-bg-card rounded-xl border border-border-light p-12 text-center">
            <div class="w-16 h-16 mx-auto mb-4 bg-amber-50 rounded-full flex items-center justify-center">
              <svg class="w-8 h-8 text-amber-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
              </svg>
            </div>
            <h3 class="text-lg font-semibold text-primary mb-2">Riwayat Gagal Dimuat</h3>
            <p class="text-sm text-text-secondary mb-1">Backend tidak terhubung — server mungkin sedang mati.</p>
            <p class="text-xs text-text-muted mb-6">Jalankan backend terlebih dahulu, lalu klik Coba Lagi. Riwayat Anda tetap tersimpan di database.</p>
            <button
              @click="retryHistory"
              class="inline-flex items-center gap-2 px-6 py-2.5 bg-accent hover:bg-accent-hover text-white font-semibold rounded-lg transition-all"
            >
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" /></svg>
              Coba Lagi
            </button>
          </div>

          <div v-if="filteredHistory.length === 0 && !searchStore.historyError" class="bg-bg-card rounded-xl border border-border-light p-12 text-center">
            <div class="w-16 h-16 mx-auto mb-4 bg-gray-100 rounded-full flex items-center justify-center">
              <svg class="w-8 h-8 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
              </svg>
            </div>
            <h3 class="text-lg font-semibold text-primary mb-2">Belum Ada Riwayat</h3>
            <p class="text-sm text-text-secondary mb-6">Mulai analisis produk pertama Anda di Beranda.</p>
            <router-link
              to="/"
              class="inline-flex items-center gap-2 px-6 py-2.5 bg-accent hover:bg-accent-hover text-white font-semibold rounded-lg transition-all"
            >
              Mulai Analisis
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
              </svg>
            </router-link>
          </div>
        </div>

        <div class="mt-6 flex items-center justify-between">
          <button
            v-if="filteredHistory.length > 0"
            @click="clearAllHistory"
            class="px-4 py-2 text-xs text-danger hover:bg-red-50 rounded-lg transition-colors"
          >
            Bersihkan Semua Riwayat
          </button>
          <div v-else></div>
          <p class="text-xs text-text-muted">{{ filteredHistory.length }} dari {{ searchStore.searchHistory.length }} riwayat</p>
        </div>
      </div>
    </main>

    <footer class="pt-6 pb-[calc(1.5rem+env(safe-area-inset-bottom,0px))] text-center text-xs text-text-muted border-t border-border-light bg-bg-card">
      <p>&copy; 2024 MarketRadar. All rights reserved.</p>
    </footer>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/layout/AppHeader.vue'
import { useSearchStore } from '../stores/search'
import { backendStatus } from '../services/backendStatus'

const router = useRouter()
const searchStore = useSearchStore()

const searchQuery = ref('')
const filterCategory = ref('')
const isSavingAutoCrawl = ref(false)
const autoSyncSaved = ref(false)
const syncingAll = ref(false)
const merging = ref(false)
const syncProgress = ref('')
const syncResult = ref(null)
const selectedIds = ref([])
// '' = "Marketplace Tersimpan": sync batch memakai marketplace masing-masing
// riwayat (default 'all' dulu bikin semua riwayat ikut ke-flip jadi 'all')
const syncMarketplace = ref('')

const isAutoSyncEnabled = computed(() => {
  return searchStore.autoCrawlKeywords.some(kw => kw.auto_crawl)
})

const crawlHour = computed({
  get: () => searchStore.autoCrawlHour,
  set: (val) => { searchStore.autoCrawlHour = val },
})

const retryHistory = () => {
  searchStore.fetchHistory()
}

onMounted(() => {
  searchStore.fetchHistory()
  searchStore.fetchAutoCrawlSettings()
})

// Begitu backend kembali online (terdeteksi banner/interceptor), muat ulang riwayat otomatis
watch(() => backendStatus.online, (online) => {
  if (online && searchStore.historyError) {
    searchStore.fetchHistory()
  }
})

const filteredHistory = computed(() => {
  return searchStore.searchHistory.filter(item => {
    const matchesSearch = !searchQuery.value ||
      item.keyword.toLowerCase().includes(searchQuery.value.toLowerCase())
    const matchesCategory = !filterCategory.value ||
      item.category?.toLowerCase().includes(filterCategory.value)
    return matchesSearch && matchesCategory
  })
})

const totalProducts = computed(() => {
  return searchStore.searchHistory.reduce((sum, item) => sum + (item.product_count || 0), 0)
})

const estimatedTimeSaved = computed(() => {
  return searchStore.searchHistory.length * 15
})

const allSelected = computed(() => {
  if (filteredHistory.value.length === 0) return false
  return filteredHistory.value.every(item => selectedIds.value.includes(item.id))
})

const toggleSelectAll = () => {
  if (allSelected.value) {
    selectedIds.value = []
  } else {
    selectedIds.value = filteredHistory.value.map(item => item.id)
  }
}

const syncSelected = async () => {
  if (selectedIds.value.length === 0) return
  if (syncingAll.value) return
  syncingAll.value = true
  syncResult.value = null

  const total = selectedIds.value.length
  const idsToSync = [...selectedIds.value]
  let completed = 0
  let synced = 0
  let failed = 0

  syncProgress.value = `0/${total}`

  const promises = idsToSync.map(async (id) => {
    try {
      await searchStore.syncSearch(id, syncMarketplace.value)
      synced++
    } catch (e) {
      failed++
    } finally {
      completed++
      syncProgress.value = `${completed}/${total}`
    }
  })

  await Promise.allSettled(promises)

  syncResult.value = {
    success: failed === 0,
    message: `Sync selesai: ${synced} berhasil, ${failed} gagal dari ${total} keyword.`
  }
  selectedIds.value = []
  syncingAll.value = false
  setTimeout(() => { syncResult.value = null }, 5000)
}

const mergeSelected = async () => {
  if (selectedIds.value.length < 2) return
  merging.value = true
  syncResult.value = null
  try {
    await searchStore.mergeSearches([...selectedIds.value])
    selectedIds.value = []
    router.push('/dashboard')
  } catch (e) {
    syncResult.value = {
      success: false,
      message: e.response?.data?.detail || 'Gagal menggabungkan data.'
    }
    setTimeout(() => { syncResult.value = null }, 5000)
  } finally {
    merging.value = false
  }
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  const now = new Date()
  const diff = now - date
  const hours = Math.floor(diff / (1000 * 60 * 60))
  const days = Math.floor(hours / 24)
  if (hours < 1) return 'Baru saja'
  if (hours < 24) return `${hours} jam lalu`
  if (days === 1) return 'Kemarin'
  if (days < 7) return `${days} Hari Lalu`
  return date.toLocaleDateString('id-ID', { day: 'numeric', month: 'long', year: 'numeric' })
}

const formatPrice = (price) => {
  return Number(price || 0).toLocaleString('id-ID')
}

const formatAvgSales = (item) => {
  const volume = parseInt(item.market_volume) || 0
  const count = item.product_count || 0
  return count > 0 ? Math.round(volume / count).toLocaleString('id-ID') : '0'
}

const openAnalysis = async (item) => {
  await searchStore.openSearch(item.id)
  router.push('/dashboard')
}

const deleteHistory = async (id) => {
  if (confirm('Hapus riwayat pencarian ini?')) {
    await searchStore.deleteSearch(id)
  }
}

const clearAllHistory = async () => {
  if (confirm('Hapus semua riwayat pencarian?')) {
    await searchStore.clearHistory()
  }
}

const getAutoCrawlStatus = (searchId) => {
  const kw = searchStore.autoCrawlKeywords.find(k => k.search_id === searchId)
  return kw ? kw.auto_crawl : false
}

const toggleKeyword = (searchId) => {
  searchStore.toggleAutoCrawlKeyword(searchId)
}

const toggleSelection = (searchId) => {
  const index = selectedIds.value.indexOf(searchId)
  if (index === -1) {
    selectedIds.value.push(searchId)
  } else {
    selectedIds.value.splice(index, 1)
  }
}

const toggleGlobalAutoSync = () => {
  const allEnabled = searchStore.autoCrawlKeywords.every(kw => kw.auto_crawl)
  searchStore.autoCrawlKeywords.forEach(kw => {
    kw.auto_crawl = !allEnabled
  })
}

const handleSaveAutoCrawl = async () => {
  isSavingAutoCrawl.value = true
  autoSyncSaved.value = false
  try {
    await searchStore.saveAutoCrawlSettings()
    autoSyncSaved.value = true
    setTimeout(() => { autoSyncSaved.value = false }, 3000)
  } catch (e) {
    alert('Gagal menyimpan pengaturan auto-crawl')
  } finally {
    isSavingAutoCrawl.value = false
  }
}
</script>
