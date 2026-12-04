<template>
  <div class="min-h-screen flex flex-col bg-bg-main">
    <AppHeader />

    <main class="flex-1 flex flex-col items-center justify-center px-4 py-12">
      <!-- Live Status Badge -->
      <div class="inline-flex items-center gap-2.5 bg-accent-lighter px-4 py-2 rounded-full text-sm text-accent font-medium mb-6 animate-fade-in">
        <span class="relative flex h-2.5 w-2.5">
          <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-accent opacity-75"></span>
          <span class="relative inline-flex rounded-full h-2.5 w-2.5 bg-accent"></span>
        </span>
        Engine Aktif &bull; 12,450 Data Produk Dipantau Hari Ini
      </div>

      <!-- Heading -->
      <h1 class="text-4xl md:text-5xl font-bold text-primary text-center mb-4 animate-fade-in" style="animation-delay: 0.1s">
        Analisis Tren Pasar Secara Real-Time.
      </h1>
      <p class="text-text-secondary text-lg text-center max-w-2xl mb-12 animate-fade-in" style="animation-delay: 0.2s">
        Temukan peluang produk tersembunyi, pantau kompetitor, dan buat keputusan bisnis berdasarkan data terakurat hari ini.
      </p>

      <!-- Search Card -->
      <div class="w-full max-w-3xl bg-bg-card rounded-2xl shadow-card border border-border-light p-6 md:p-8 animate-fade-in" style="animation-delay: 0.3s">
        <form @submit.prevent="handleSearch">
          <div class="relative mb-4">
            <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
              <svg class="w-6 h-6 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>
            <input
              v-model="searchKeyword"
              type="text"
              placeholder="Ketik produk yang ingin dianalisis (contoh: Helm Bogo Retro, Kemeja Pria)"
              class="block w-full pl-12 pr-4 py-4 bg-[#F8F9FA] border border-border-color rounded-xl text-base text-primary placeholder-text-muted focus:ring-2 focus:ring-accent focus:border-accent focus:bg-white transition-all outline-none"
            />
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-4 gap-3 mb-4">
            <div class="relative">
              <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <svg class="w-5 h-5 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
                </svg>
              </div>
              <select
                v-model="sortBy"
                class="block w-full pl-10 pr-10 py-2.5 bg-[#F8F9FA] border border-border-color rounded-xl text-sm text-primary appearance-none focus:ring-2 focus:ring-accent focus:border-accent focus:bg-white transition-all outline-none cursor-pointer"
              >
                <option value="default">Urutkan Default</option>
                <option value="8">Penjualan Tertinggi</option>
                <option value="5">Rating / Ulasan Tertinggi</option>
                <option value="best">Terbaik / Top Performer</option>
              </select>
              <div class="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none">
                <svg class="w-4 h-4 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                </svg>
              </div>
            </div>

            <div class="relative">
              <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <svg class="w-5 h-5 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
                </svg>
              </div>
              <select
                v-model.number="productLimit"
                class="block w-full pl-10 pr-10 py-2.5 bg-[#F8F9FA] border border-border-color rounded-xl text-sm text-primary appearance-none focus:ring-2 focus:ring-accent focus:border-accent focus:bg-white transition-all outline-none cursor-pointer"
              >
                <option :value="5">5 Produk</option>
                <option :value="10">10 Produk</option>
                <option :value="15">15 Produk</option>
                <option :value="20">20 Produk</option>
              </select>
              <div class="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none">
                <svg class="w-4 h-4 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                </svg>
              </div>
            </div>

            <div class="relative">
              <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <svg class="w-5 h-5 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                </svg>
              </div>
              <select
                v-model.number="reviewLimit"
                class="block w-full pl-10 pr-10 py-2.5 bg-[#F8F9FA] border border-border-color rounded-xl text-sm text-primary appearance-none focus:ring-2 focus:ring-accent focus:border-accent focus:bg-white transition-all outline-none cursor-pointer"
              >
                <option :value="5">5 Ulasan</option>
                <option :value="10">10 Ulasan</option>
                <option :value="20">20 Ulasan</option>
                <option :value="30">30 Ulasan</option>
                <option :value="40">40 Ulasan</option>
              </select>
              <div class="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none">
                <svg class="w-4 h-4 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                </svg>
              </div>
            </div>

            <div class="relative">
              <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <svg class="w-5 h-5 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
                </svg>
              </div>
              <select
                v-model="marketplace"
                class="block w-full pl-10 pr-10 py-2.5 bg-[#F8F9FA] border border-border-color rounded-xl text-sm text-primary appearance-none focus:ring-2 focus:ring-accent focus:border-accent focus:bg-white transition-all outline-none cursor-pointer"
              >
                <option value="tokopedia">Tokopedia (Stabil)</option>
                <option value="tiktok">TikTok Shop (Aktif)</option>
                <option value="all">Tokopedia & TikTok Shop</option>
              </select>
              <div class="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none">
                <svg class="w-4 h-4 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                </svg>
              </div>
            </div>
          </div>

          <button
            type="submit"
            :disabled="!searchKeyword || isSearching"
            class="w-full bg-accent hover:bg-accent-hover text-white font-semibold py-3 px-8 rounded-xl transition-all flex items-center justify-center gap-2 disabled:opacity-60 disabled:cursor-not-allowed shadow-sm hover:shadow-md"
          >
            <span v-if="!isSearching">Mulai Analisis</span>
            <span v-else class="flex items-center gap-2">
              <svg class="animate-spin w-5 h-5" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Menganalisis...
            </span>
            <svg v-if="!isSearching" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
            </svg>
          </button>

          <!-- Kuota Harian Riset Baru -->
          <div v-if="searchStore.quotaInfo" class="mt-3 flex flex-wrap items-center justify-between gap-2 text-xs text-text-secondary px-1">
            <span>
              <template v-if="searchStore.quotaInfo.unlimited">
                Kuota riset baru hari ini: <strong class="text-accent">Unlimited (Admin)</strong>
              </template>
              <template v-else>
                Sisa riset keyword baru hari ini:
                <strong :class="searchStore.quotaInfo.remaining > 0 ? 'text-accent' : 'text-red-600'">
                  {{ searchStore.quotaInfo.remaining }} / {{ searchStore.quotaInfo.limit }}
                </strong>
              </template>
            </span>
            <span class="text-text-muted">Keyword yang sudah tersedia hari ini gratis kuota.</span>
          </div>
        </form>
      </div>

      <!-- Keyword Tersedia Hari Ini (0 Kuota) -->
      <div v-if="searchStore.todayKeywords.length > 0" class="mt-6 text-center animate-fade-in">
        <p class="text-xs font-medium text-accent mb-2.5">Tersedia Hari Ini (Instan &amp; Gratis Kuota):</p>
        <div class="flex flex-wrap justify-center gap-2">
          <button
            v-for="item in searchStore.todayKeywords"
            :key="`${item.keyword}-${item.marketplace}`"
            @click="quickSearch(item.keyword, item.marketplace)"
            class="inline-flex items-center gap-1.5 px-3.5 py-1.5 bg-accent-lighter border border-accent/20 rounded-full text-xs font-medium text-accent hover:bg-accent hover:text-white transition-all"
          >
            {{ item.keyword }}
            <span class="opacity-75 text-[10px]">({{ item.marketplace === 'tiktok' ? 'TikTok' : item.marketplace === 'all' ? 'Semua' : 'Tokopedia' }})</span>
          </button>
        </div>
      </div>

      <!-- Trending Keywords -->
      <div class="mt-8 text-center animate-fade-in" style="animation-delay: 0.4s">
        <p class="text-sm text-text-muted mb-3">Kata Kunci Populer:</p>
        <div class="flex flex-wrap justify-center gap-2">
          <button
            v-for="item in popularKeywords"
            :key="item.keyword"
            @click="quickSearch(item.keyword)"
            class="inline-flex items-center gap-1.5 px-4 py-2 bg-white border border-slate-200 rounded-full text-sm text-slate-600 hover:border-accent hover:text-accent hover:shadow-sm transition-all"
          >
            <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
              <path stroke-linecap="round" stroke-linejoin="round" d="M7 17L17 7M17 7H7M17 7v10" />
            </svg>
            {{ item.keyword }}
          </button>
        </div>
      </div>
    </main>

    <footer class="pt-6 pb-[calc(1.5rem+env(safe-area-inset-bottom,0px))] text-center text-xs text-text-muted border-t border-border-light bg-bg-card">
      <div class="flex items-center justify-center gap-2 mb-1.5">
        <img src="../assets/logo.svg" alt="MarketRadar" class="w-5 h-5 rounded-full" />
        <span class="font-semibold text-text-secondary">MarketRadar</span>
      </div>
      <p>&copy; 2024 MarketRadar. All rights reserved.</p>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/layout/AppHeader.vue'
import { useSearchStore } from '../stores/search'

const router = useRouter()
const searchStore = useSearchStore()

onMounted(() => {
  searchStore.fetchQuota()
})

const searchKeyword = ref('')
const sortBy = ref('default')
const productLimit = ref(10)
const reviewLimit = ref(10)
const marketplace = ref('tokopedia')
const isSearching = ref(false)

const popularKeywords = [
  { keyword: 'Skincare Pria' },
  { keyword: 'Kemeja Linen' },
  { keyword: 'Helm Bogo Retro' },
  { keyword: 'Wireless Earphone' }
]

const quickSearch = (keyword, mp = null) => {
  searchKeyword.value = keyword
  if (mp) marketplace.value = mp
  handleSearch()
}

const handleSearch = async () => {
  if (!searchKeyword.value) return
  isSearching.value = true
  searchStore.setCurrentSearch({
    keyword: searchKeyword.value,
    sort_by: sortBy.value,
    product_limit: productLimit.value,
    review_limit: reviewLimit.value,
    marketplace: marketplace.value,
  })
  router.push('/loading')
}
</script>
