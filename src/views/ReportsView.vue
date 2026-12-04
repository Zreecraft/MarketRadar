<template>
  <div class="min-h-screen flex flex-col bg-bg-main">
    <AppHeader />

    <main class="flex-1 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8 flex flex-col">
      <div class="w-full flex-1">
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
          <div>
            <h1 class="text-3xl font-bold text-primary mb-2">Laporan Analisis Pasar</h1>
            <p class="text-text-secondary">Unduh laporan lengkap dalam format Excel untuk presentasi dan analisis mendalam.</p>
          </div>
          <router-link to="/" class="px-5 py-2.5 bg-accent hover:bg-accent-hover text-white font-semibold rounded-xl transition-all flex items-center gap-2 shadow-sm hover:shadow-md">
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
            </svg>
            Buat Laporan Baru
          </router-link>
        </div>

        <!-- Stats Cards -->
        <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <div class="bg-bg-card rounded-xl border border-border-light p-5">
            <div class="flex items-center justify-between mb-3">
              <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Total Laporan</p>
              <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
            </div>
            <p class="text-3xl font-bold text-primary">{{ reports.length }}</p>
            <p class="text-xs text-accent mt-1">File tersedia</p>
          </div>
          <div class="bg-bg-card rounded-xl border border-border-light p-5">
            <div class="flex items-center justify-between mb-3">
              <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Total Produk</p>
              <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
                </svg>
              </div>
            </div>
            <p class="text-3xl font-bold text-primary">{{ totalProducts.toLocaleString('id-ID') }}</p>
            <p class="text-xs text-accent mt-1">Data tersimpan</p>
          </div>
          <div class="bg-bg-card rounded-xl border border-border-light p-5">
            <div class="flex items-center justify-between mb-3">
              <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Rata-rata Rating</p>
              <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                <svg class="w-5 h-5 text-amber-400 fill-current" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" /></svg>
              </div>
            </div>
            <p class="text-3xl font-bold text-primary">{{ avgRating }}</p>
            <p class="text-xs text-accent mt-1">Dari semua laporan</p>
          </div>
          <div class="bg-bg-card rounded-xl border border-border-light p-5">
            <div class="flex items-center justify-between mb-3">
              <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Format</p>
              <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
            </div>
            <p class="text-3xl font-bold text-primary">.XLSX</p>
            <p class="text-xs text-accent mt-1">3 sheet analisis</p>
          </div>
        </div>

        <!-- Reports List -->
        <div v-if="reports.length > 0" class="space-y-4">
          <div
            v-for="report in reports"
            :key="report.id"
            class="bg-bg-card rounded-xl border border-border-light overflow-hidden transition-all hover:shadow-card-hover"
          >
            <!-- Report Header -->
            <div
              class="p-5 cursor-pointer flex flex-col lg:flex-row lg:items-center justify-between gap-4"
              @click="toggleExpand(report.id)"
            >
              <div class="flex items-center gap-4 flex-1">
                <div class="w-12 h-12 bg-accent-lighter rounded-xl flex items-center justify-center flex-shrink-0">
                  <svg class="w-6 h-6 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                </div>
                <div class="flex-1 min-w-0">
                  <h3 class="text-lg font-bold text-primary truncate">Laporan "{{ report.keyword }}"</h3>
                  <div class="flex flex-wrap items-center gap-3 mt-1 text-xs text-text-muted">
                    <span>{{ formatDate(report.created_at) }}</span>
                    <span class="w-1 h-1 bg-text-muted rounded-full"></span>
                    <span>{{ report.total_products }} produk</span>
                    <span class="w-1 h-1 bg-text-muted rounded-full"></span>
                    <span>Rp {{ (report.avg_price || 0).toLocaleString('id-ID') }} avg</span>
                  </div>
                </div>
              </div>
              <div class="flex items-center gap-3">
                <div class="hidden md:flex items-center gap-6 text-sm mr-4">
                  <div class="text-center">
                    <p class="text-xs text-text-muted">Volume</p>
                    <p class="font-bold text-primary">{{ report.market_volume || 0 }}</p>
                  </div>
                  <div class="text-center">
                    <p class="text-xs text-text-muted">Rating</p>
                    <p class="font-bold text-amber-500">{{ report.avg_rating || 'N/A' }} ★</p>
                  </div>
                </div>
                <button
                  @click.stop="downloadReport(report)"
                  :disabled="downloadingId === report.id"
                  class="px-5 py-2.5 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-lg transition-all flex items-center gap-2 disabled:opacity-50 shadow-sm hover:shadow-md"
                >
                  <svg v-if="downloadingId !== report.id" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                  </svg>
                  <svg v-else class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
                  </svg>
                  {{ downloadingId === report.id ? 'Mengunduh...' : 'Unduh Laporan' }}
                </button>
                <svg
                  class="w-5 h-5 text-text-muted transition-transform"
                  :class="{ 'rotate-180': expandedId === report.id }"
                  fill="none" viewBox="0 0 24 24" stroke="currentColor"
                >
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                </svg>
              </div>
            </div>

            <!-- Expanded Preview -->
            <div v-if="expandedId === report.id" class="border-t border-border-light p-5 bg-[#FAFBFC]">
              <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                <div class="bg-white rounded-lg border border-border-light p-4">
                  <p class="text-xs text-text-muted uppercase tracking-wider mb-1">Rata-rata Harga</p>
                  <p class="text-xl font-bold text-accent">Rp {{ (report.avg_price || 0).toLocaleString('id-ID') }}</p>
                </div>
                <div class="bg-white rounded-lg border border-border-light p-4">
                  <p class="text-xs text-text-muted uppercase tracking-wider mb-1">Volume Pasar</p>
                  <p class="text-xl font-bold text-primary">{{ report.market_volume || 0 }} unit</p>
                </div>
                <div class="bg-white rounded-lg border border-border-light p-4">
                  <p class="text-xs text-text-muted uppercase tracking-wider mb-1">Rating Rata-rata</p>
                  <p class="text-xl font-bold text-amber-500">{{ report.avg_rating || '0.0' }} ★</p>
                </div>
              </div>
              <div class="bg-white rounded-lg border border-border-light p-4">
                <p class="text-xs text-text-muted uppercase tracking-wider mb-2">Isi Laporan Excel</p>
                <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
                  <div class="flex items-center gap-2 text-sm text-primary">
                    <span class="w-6 h-6 bg-accent-lighter rounded flex items-center justify-center text-xs font-bold text-accent">1</span>
                    Ringkasan Analisis - Insight & rekomendasi pasar
                  </div>
                  <div class="flex items-center gap-2 text-sm text-primary">
                    <span class="w-6 h-6 bg-accent-lighter rounded flex items-center justify-center text-xs font-bold text-accent">2</span>
                    Data Produk - Tabel lengkap + hyperlink
                  </div>
                  <div class="flex items-center gap-2 text-sm text-primary">
                    <span class="w-6 h-6 bg-accent-lighter rounded flex items-center justify-center text-xs font-bold text-accent">3</span>
                    Analisis & Insight - Ranking & distribusi harga
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Empty State -->
        <div v-else class="bg-bg-card rounded-xl border border-border-light p-16 text-center">
          <div class="w-20 h-20 mx-auto mb-6 bg-gray-100 rounded-2xl flex items-center justify-center">
            <svg class="w-10 h-10 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
          </div>
          <h3 class="text-xl font-bold text-primary mb-2">Belum Ada Laporan</h3>
          <p class="text-text-secondary mb-8 max-w-md mx-auto">Mulai analisis produk dari Beranda, lalu unduh laporannya dari Dasbor untuk menyimpan laporan pertama Anda.</p>
          <router-link to="/" class="inline-flex items-center gap-2 px-6 py-3 bg-accent hover:bg-accent-hover text-white font-semibold rounded-xl transition-all shadow-sm hover:shadow-md">
            Mulai Analisis
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
            </svg>
          </router-link>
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
import { ref, computed, onMounted } from 'vue'
import AppHeader from '../components/layout/AppHeader.vue'
import { useSearchStore } from '../stores/search'
import { downloadExcel } from '../services/api'

const searchStore = useSearchStore()
const downloadingId = ref(null)
const expandedId = ref(null)

const reports = computed(() => searchStore.searchHistory)

const totalProducts = computed(() => {
  return reports.value.reduce((sum, r) => sum + (r.total_products || 0), 0)
})

const avgRating = computed(() => {
  const items = reports.value.filter(r => r.avg_rating > 0)
  if (items.length === 0) return '0.0'
  const sum = items.reduce((s, r) => s + (r.avg_rating || 0), 0)
  return (sum / items.length).toFixed(1)
})

const toggleExpand = (id) => {
  expandedId.value = expandedId.value === id ? null : id
}

const formatDate = (dateStr) => {
  const d = new Date(dateStr)
  return d.toLocaleDateString('id-ID', { day: 'numeric', month: 'long', year: 'numeric' })
}

const downloadReport = async (report) => {
  try {
    downloadingId.value = report.id
    const filename = `MarketRadar_Laporan_${report.keyword.replace(/\s+/g, '_')}.xlsx`
    await downloadExcel(report.id, filename)
  } catch (e) {
    console.error('Gagal mengunduh laporan:', e)
    alert('Gagal mengunduh laporan. Pastikan backend berjalan.')
  } finally {
    downloadingId.value = null
  }
}

onMounted(async () => {
  if (searchStore.searchHistory.length === 0) {
    await searchStore.fetchHistory()
  }
})
</script>
