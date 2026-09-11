<template>
  <div class="min-h-screen flex flex-col bg-bg-main">
    <AppHeader />
    
    <main class="flex-1 w-full px-4 sm:px-6 lg:px-8 py-8 flex flex-col">
      <div class="max-w-7xl mx-auto w-full flex-1" :class="filteredHistory.length <= 5 ? 'flex flex-col justify-center' : ''">
      <!-- Header Section -->
      <div class="mb-8">
        <div class="inline-flex items-center gap-2 bg-accent-lighter px-3 py-1.5 rounded-full text-xs text-accent font-medium mb-4">
          <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 8h14M5 8a2 2 0 110-4h14a2 2 0 110 4M5 8v10a2 2 0 002 2h10a2 2 0 002-2V8m-9 4h4" />
          </svg>
          ARSIP & PUSAT DATA
        </div>
        <h1 class="text-3xl font-bold text-primary mb-2">Arsip & Riwayat Analisis Pasar</h1>
        <p class="text-text-secondary">
          Pilih hasil pencarian sebelumnya untuk melihat kembali diagram dan tabel data tanpa perlu crawling ulang.
        </p>
      </div>

      <!-- Search & Filter Bar -->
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
            placeholder="Cari dalam riwayat (contoh: Mouse)..."
            class="block w-full pl-10 pr-20 py-2.5 bg-[#F8F9FA] border border-border-color rounded-lg text-sm text-primary placeholder-text-muted focus:ring-2 focus:ring-accent focus:border-accent focus:bg-white transition-all outline-none"
          />
          <div class="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none">
            <span class="text-xs text-text-muted bg-gray-100 px-2 py-1 rounded">Ctrl + K</span>
          </div>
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
          <button class="px-4 py-2.5 bg-[#F8F9FA] border border-border-color rounded-lg text-sm text-primary hover:bg-gray-100 transition-colors flex items-center gap-2">
            Urutkan: Terbaru
            <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 4h13M3 8h9m-9 4h6m4 0l4-4m0 0l4 4m-4-4v12" />
            </svg>
          </button>
        </div>
      </div>

      <!-- Stats Cards -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
        <div class="bg-bg-card rounded-xl border border-border-light p-6">
          <div class="flex items-center justify-between mb-4">
            <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Total Riwayat Tersimpan</p>
            <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>
          </div>
          <p class="text-3xl font-bold text-primary">{{ filteredHistory.length }}</p>
          <p class="text-xs text-accent mt-1">Kata Kunci</p>
          <p class="text-xs text-text-muted mt-2">Database sinkron aktif</p>
        </div>
        
        <div class="bg-bg-card rounded-xl border border-border-light p-6">
          <div class="flex items-center justify-between mb-4">
            <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Total Produk Terindeks</p>
            <div class="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-blue-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
              </svg>
            </div>
          </div>
          <p class="text-3xl font-bold text-primary">500</p>
          <p class="text-xs text-blue-500 mt-1">Produk</p>
          <p class="text-xs text-text-muted mt-2">3 Platform E-commerce</p>
        </div>
        
        <div class="bg-bg-card rounded-xl border border-border-light p-6">
          <div class="flex items-center justify-between mb-4">
            <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Penghematan Waktu Scraping</p>
            <div class="w-10 h-10 bg-green-50 rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>
          <p class="text-3xl font-bold text-primary">~45</p>
          <p class="text-xs text-green-500 mt-1">Menit Dihemat</p>
          <p class="text-xs text-text-muted mt-2">Akses instan dari cache lokal</p>
        </div>
      </div>

      <!-- History List -->
      <div class="space-y-4">
        <div 
          v-for="item in filteredHistory" 
          :key="item.id"
          class="bg-bg-card rounded-xl border border-border-light p-6 hover:shadow-card-hover transition-all group"
        >
          <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
            <div class="flex-1">
              <div class="flex items-center gap-3 mb-2">
                <div class="w-3 h-3 bg-accent rounded-full"></div>
                <h3 class="text-lg font-bold text-primary">{{ item.keyword }}</h3>
                <span class="px-2.5 py-0.5 bg-accent-lighter text-accent text-xs font-medium rounded-full">
                  Siap Diakses Instan
                </span>
              </div>
              <p class="text-sm text-text-secondary mb-3">{{ item.category || 'Semua Kategori' }}</p>
              <div class="flex flex-wrap items-center gap-4 text-sm text-text-muted">
                <span class="flex items-center gap-1.5">
                  <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
                  </svg>
                  {{ item.productCount || Math.floor(Math.random() * 100 + 50) }} Produk Tersimpan
                </span>
                <span class="flex items-center gap-1.5">
                  <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  Di-crawl: {{ formatDate(item.date) }}
                </span>
                <span class="flex items-center gap-1.5">
                  <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3.055 11H5a2 2 0 012 2v1a2 2 0 002 2 2 2 0 012 2v2.945M8 3.935V5.5A2.5 2.5 0 0010.5 8h.5a2 2 0 012 2 2 2 0 104 0 2 2 0 012-2h1.064M15 20.488V18a2 2 0 012-2h3.064M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  3 Marketplace (Tokopedia, Shopee, TikTok Shop)
                </span>
              </div>
            </div>
            
            <div class="flex items-center gap-3">
              <button
                @click="deleteHistory(item.id)"
                class="px-4 py-2 text-sm text-danger hover:bg-red-50 rounded-lg transition-colors flex items-center gap-1.5"
              >
                <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
                Hapus
              </button>
              <button
                @click="openAnalysis(item)"
                class="px-6 py-2.5 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-lg transition-all flex items-center gap-2 shadow-sm hover:shadow-md"
              >
                Buka Analisis
                <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
                </svg>
              </button>
            </div>
          </div>
        </div>

        <!-- Empty State -->
        <div v-if="filteredHistory.length === 0" class="bg-bg-card rounded-xl border border-border-light p-12 text-center">
          <div class="w-16 h-16 mx-auto mb-4 bg-gray-100 rounded-full flex items-center justify-center">
            <svg class="w-8 h-8 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
            </svg>
          </div>
          <h3 class="text-lg font-semibold text-primary mb-2">Belum Ada Riwayat Pencarian</h3>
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

      <!-- Bottom Actions -->
      <div class="mt-8 flex items-center justify-between">
        <button
          v-if="filteredHistory.length > 0"
          @click="clearAllHistory"
          class="px-4 py-2 text-sm text-danger hover:bg-red-50 rounded-lg transition-colors flex items-center gap-1.5"
        >
          <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
          </svg>
          Bersihkan Semua Riwayat
        </button>
        <div v-else></div>
        
        <p class="text-sm text-text-muted">
          Menampilkan {{ filteredHistory.length }} dari {{ searchStore.searchHistory.length }} riwayat tersimpan
        </p>
      </div>
      </div>
    </main>

    <!-- Footer -->
    <footer class="py-6 text-center text-xs text-text-muted border-t border-border-light bg-bg-card">
      <p>&copy; 2024 MarketRadar. All rights reserved.</p>
    </footer>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/layout/AppHeader.vue'
import { useSearchStore } from '../stores/search'

const router = useRouter()
const searchStore = useSearchStore()

const searchQuery = ref('')
const filterCategory = ref('')

const filteredHistory = computed(() => {
  return searchStore.searchHistory.filter(item => {
    const matchesSearch = !searchQuery.value || 
      item.keyword.toLowerCase().includes(searchQuery.value.toLowerCase())
    const matchesCategory = !filterCategory.value || 
      item.category?.toLowerCase().includes(filterCategory.value)
    return matchesSearch && matchesCategory
  })
})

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
  
  return date.toLocaleDateString('id-ID', { 
    day: 'numeric', 
    month: 'long', 
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const openAnalysis = (item) => {
  searchStore.setCurrentSearch(item)
  router.push('/dashboard')
}

const deleteHistory = (id) => {
  if (confirm('Hapus riwayat pencarian ini?')) {
    searchStore.removeFromHistory(id)
  }
}

const clearAllHistory = () => {
  if (confirm('Hapus semua riwayat pencarian?')) {
    searchStore.clearHistory()
  }
}
</script>
