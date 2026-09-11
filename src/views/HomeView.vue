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

          <div class="flex flex-col sm:flex-row gap-4">
            <div class="relative flex-1">
              <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <svg class="w-5 h-5 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                </svg>
              </div>
              <select
                v-model="selectedCategory"
                class="block w-full pl-10 pr-10 py-3 bg-[#F8F9FA] border border-border-color rounded-xl text-sm text-primary appearance-none focus:ring-2 focus:ring-accent focus:border-accent focus:bg-white transition-all outline-none cursor-pointer"
              >
                <option value="">Semua Kategori</option>
                <option value="elektronik">Elektronik</option>
                <option value="fashion">Fashion</option>
                <option value="kesehatan">Kesehatan & Kecantikan</option>
                <option value="rumah">Rumah & Dapur</option>
                <option value="otomotif">Otomotif</option>
              </select>
              <div class="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none">
                <svg class="w-4 h-4 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                </svg>
              </div>
            </div>

            <div class="relative flex-1">
              <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <svg class="w-5 h-5 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
                </svg>
              </div>
              <select
                v-model="selectedSegment"
                class="block w-full pl-10 pr-10 py-3 bg-[#F8F9FA] border border-border-color rounded-xl text-sm text-primary appearance-none focus:ring-2 focus:ring-accent focus:border-accent focus:bg-white transition-all outline-none cursor-pointer"
              >
                <option value="">Semua Segmen</option>
                <option value="premium">Premium</option>
                <option value="mid">Mid-Range</option>
                <option value="budget">Budget</option>
              </select>
              <div class="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none">
                <svg class="w-4 h-4 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                </svg>
              </div>
            </div>

            <button
              type="submit"
              :disabled="!searchKeyword || isSearching"
              class="bg-accent hover:bg-accent-hover text-white font-semibold py-3 px-8 rounded-xl transition-all flex items-center justify-center gap-2 disabled:opacity-60 disabled:cursor-not-allowed shadow-sm hover:shadow-md whitespace-nowrap"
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
          </div>
        </form>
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

    <footer class="py-6 text-center text-xs text-text-muted border-t border-border-light bg-bg-card">
      <p>&copy; 2024 MarketRadar. All rights reserved.</p>
    </footer>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/layout/AppHeader.vue'
import { useSearchStore } from '../stores/search'

const router = useRouter()
const searchStore = useSearchStore()

const searchKeyword = ref('')
const selectedCategory = ref('')
const selectedSegment = ref('')
const isSearching = ref(false)

const popularKeywords = [
  { keyword: 'Skincare Pria' },
  { keyword: 'Kemeja Linen' },
  { keyword: 'Helm Bogo Retro' },
  { keyword: 'Wireless Earphone' }
]

const quickSearch = (keyword) => {
  searchKeyword.value = keyword
  handleSearch()
}

const handleSearch = async () => {
  if (!searchKeyword.value) return
  isSearching.value = true
  searchStore.addToHistory({
    keyword: searchKeyword.value,
    category: selectedCategory.value,
    segment: selectedSegment.value
  })
  searchStore.setCurrentSearch({
    keyword: searchKeyword.value,
    category: selectedCategory.value,
    segment: selectedSegment.value
  })
  router.push('/loading')
}
</script>
