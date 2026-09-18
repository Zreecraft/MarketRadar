<template>
  <div class="min-h-screen flex flex-col bg-bg-main">
    <AppHeader />

    <main class="flex-1 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8">
      <div class="bg-bg-card rounded-xl border border-border-light p-4 mb-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div class="flex items-center gap-4">
          <router-link to="/history" class="flex items-center gap-2 text-sm text-text-secondary hover:text-accent transition-colors">
            <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
            </svg>
            Arsip & Pusat Data
          </router-link>
          <div class="hidden md:block h-5 w-px bg-border-color"></div>
          <div class="flex items-center gap-2">
            <span class="text-sm text-text-secondary">Pencarian Aktif:</span>
            <span class="px-3 py-1 bg-accent-lighter text-accent text-sm font-medium rounded-lg">"{{ currentKeyword }}"</span>
          </div>
        </div>
        <div class="flex items-center gap-3">
          <div class="relative">
            <select v-model="selectedSegment" class="pl-9 pr-8 py-2 bg-[#F8F9FA] border border-border-color rounded-lg text-sm text-primary appearance-none focus:ring-2 focus:ring-accent outline-none cursor-pointer">
              <option value="all">Semua Segmen</option>
              <option value="premium">Premium (&gt; 500rb)</option>
              <option value="mid-range">Mid-Range (150rb - 500rb)</option>
              <option value="budget">Budget (&lt; 150rb)</option>
            </select>
            <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
              <svg class="w-4 h-4 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
              </svg>
            </div>
          </div>
          <div class="relative">
            <select v-model="selectedTimeFilter" class="pl-9 pr-8 py-2 bg-[#F8F9FA] border border-border-color rounded-lg text-sm text-primary appearance-none focus:ring-2 focus:ring-accent outline-none cursor-pointer">
              <option value="24h">Jam 18:00 WIB</option>
              <option value="6h">6 Jam Terakhir</option>
              <option value="1h">1 Jam Terakhir</option>
            </select>
            <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
              <svg class="w-4 h-4 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>
        </div>
      </div>

      <!-- Empty State - No Data at All -->
      <div v-if="!hasData" class="bg-bg-card rounded-xl border border-border-light p-16 text-center">
        <div class="w-20 h-20 mx-auto mb-6 bg-gray-100 rounded-2xl flex items-center justify-center">
          <svg class="w-10 h-10 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
          </svg>
        </div>
        <h3 class="text-xl font-bold text-primary mb-2">Data Belum Tersedia</h3>
        <p class="text-text-secondary mb-8 max-w-md mx-auto">Tidak ada data analisis untuk ditampilkan. Mulai pencarian produk dari halaman Beranda.</p>
        <router-link to="/" class="inline-flex items-center gap-2 px-6 py-3 bg-accent hover:bg-accent-hover text-white font-semibold rounded-xl transition-all shadow-sm hover:shadow-md">
          Mulai Analisis Produk
          <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
          </svg>
        </router-link>
      </div>

      <!-- Dashboard Content -->
      <template v-if="hasData">
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <div class="bg-bg-card rounded-xl border border-border-light p-5">
          <div class="flex items-center justify-between mb-3">
            <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">TOTAL PRODUK</p>
            <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
              </svg>
            </div>
          </div>
          <p class="text-3xl font-bold text-primary mb-1">{{ metrics.total_products.toLocaleString('id-ID') }}</p>
          <p class="text-xs text-accent">+3.2% dari bulan lalu</p>
        </div>
        <div class="bg-bg-card rounded-xl border border-border-light p-5">
          <div class="flex items-center justify-between mb-3">
            <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">RATA-RATA HARGA</p>
            <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>
          <p class="text-3xl font-bold text-primary mb-1">Rp {{ metrics.avg_price.toLocaleString('id-ID') }}</p>
          <p class="text-xs text-accent">+1.5% dari kemarin</p>
        </div>
        <div class="bg-bg-card rounded-xl border border-border-light p-5">
          <div class="flex items-center justify-between mb-3">
            <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">VOLUME PASAR</p>
            <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            </div>
          </div>
          <p class="text-3xl font-bold text-primary mb-1">{{ metrics.market_volume }} Unit</p>
          <p class="text-xs text-accent">+12.4% minggu ini</p>
        </div>
        <div class="bg-bg-card rounded-xl border border-border-light p-5">
          <div class="flex items-center justify-between mb-3">
            <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">TOP VELOCITY</p>
            <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>
          </div>
          <p class="text-3xl font-bold text-accent mb-1">{{ metrics.top_velocity }}</p>
          <p class="text-xs text-text-muted">Peak: 19:00 WIB</p>
        </div>
      </div>

      <div class="bg-bg-card rounded-xl border border-border-light p-6 mb-6">
        <div class="flex items-center justify-between mb-6">
          <div>
            <h2 class="text-lg font-bold text-primary">Tren Penjualan 24 Jam</h2>
            <p class="text-sm text-text-secondary">Monitoring real-time aktivitas transaksi global.</p>
          </div>
          <div class="flex items-center gap-2 px-3 py-1.5 bg-accent-lighter rounded-full">
            <span class="w-2 h-2 bg-accent rounded-full animate-pulse"></span>
            <span class="text-xs text-accent font-medium">Live Feed</span>
            <span v-if="lastRefresh" class="text-xs text-text-muted ml-1">{{ lastRefresh }}</span>
          </div>
          <button
            @click="handleSync"
            :disabled="searchStore.isSyncing"
            class="inline-flex items-center gap-2 px-4 py-2 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-sm hover:shadow-md"
          >
            <svg v-if="!searchStore.isSyncing" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
            <svg v-else class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
            </svg>
            {{ searchStore.isSyncing ? 'Syncing...' : 'Sync Data' }}
          </button>
        </div>

        <div class="h-72 bg-gradient-to-b from-accent/5 to-transparent rounded-xl p-2">
          <canvas ref="chartCanvas"></canvas>
        </div>
      </div>

      <div class="bg-bg-card rounded-xl border border-border-light overflow-hidden">
        <div class="p-6 border-b border-border-light">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-lg font-bold text-primary">Direktori Produk Unggulan</h2>
              <p class="text-sm text-text-secondary">Produk dengan performa dan likuiditas tertinggi.</p>
            </div>
          </div>
        </div>
        <div class="overflow-x-auto">
          <table v-if="products.length > 0" class="w-full">
            <thead class="bg-[#F8F9FA]">
              <tr>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Foto</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Nama Produk</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Harga</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Terjual</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Rating</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Velocity</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Aksi</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-border-light">
              <tr v-for="product in products" :key="product.id" class="hover:bg-[#F8F9FA] transition-colors">
                <td class="px-6 py-4">
                  <div class="w-12 h-12 bg-gray-100 rounded-lg flex items-center justify-center overflow-hidden">
                    <img
                      :src="product.image_url"
                      :alt="product.name"
                      referrerpolicy="no-referrer"
                      class="w-full h-full object-cover"
                      @error="(e) => { e.target.onerror = null; e.target.src = 'https://images.unsplash.com/photo-1609592807967-0af6d77e48b1?w=200&q=80'; }"
                    />
                  </div>
                </td>
                <td class="px-6 py-4">
                  <p class="text-sm font-medium text-primary">{{ product.title || product.name }}</p>
                  <p class="text-xs text-text-muted mt-0.5">{{ product.shop_name }}</p>
                </td>
                <td class="px-6 py-4"><p class="text-sm font-semibold text-primary">{{ product.price }}</p></td>
                <td class="px-6 py-4"><p class="text-sm text-primary">{{ product.sold }}</p></td>
                <td class="px-6 py-4">
                  <div class="flex items-center gap-1">
                    <svg class="w-4 h-4 text-amber-400 fill-current" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" /></svg>
                    <span class="text-sm text-primary font-medium">{{ product.rating_raw }}</span>
                    <span class="text-xs text-text-muted">({{ product.review_count }})</span>
                  </div>
                </td>
                <td class="px-6 py-4">
                  <span class="px-2.5 py-1 bg-accent-lighter text-accent text-xs font-medium rounded-full">{{ product.velocity }}</span>
                </td>
                <td class="px-6 py-4">
                  <router-link
                    :to="'/products/' + product.id"
                    class="inline-flex items-center gap-1.5 px-4 py-2 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-lg transition-all"
                  >
                    Lihat Detail
                    <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
                    </svg>
                  </router-link>
                </td>
              </tr>
            </tbody>
          </table>
          <!-- No Products Notice -->
          <div v-if="products.length === 0" class="p-12 text-center">
            <div class="w-16 h-16 mx-auto mb-4 bg-red-50 rounded-full flex items-center justify-center">
              <svg class="w-8 h-8 text-danger" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
              </svg>
            </div>
            <h3 class="text-lg font-semibold text-primary mb-2">Produk Tidak Ditemukan</h3>
            <p class="text-sm text-text-secondary mb-2 max-w-md mx-auto">{{ searchStore.scraperError || 'Scraper tidak dapat mengambil data dari marketplace.' }}</p>
            <p class="text-xs text-text-muted mb-6">Coba kata kunci lain atau coba lagi nanti.</p>
            <router-link to="/" class="inline-flex items-center gap-2 px-5 py-2.5 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-lg transition-all">
              Coba Kata Kunci Lain
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
              </svg>
            </router-link>
          </div>
        </div>
        <div v-if="products.length > 0" class="px-6 py-4 border-t border-border-light flex items-center justify-between">
          <p class="text-sm text-text-secondary">Menampilkan {{ products.length }} dari {{ metrics.total_products.toLocaleString('id-ID') }} produk{{ selectedSegment !== 'all' ? ' (filtered)' : '' }}</p>
          <div class="flex items-center gap-2">
            <button class="px-3 py-1.5 text-sm text-text-secondary hover:bg-gray-100 rounded-lg transition-colors">Sebelumnya</button>
            <button class="px-3 py-1.5 text-sm bg-accent text-white rounded-lg">1</button>
            <button class="px-3 py-1.5 text-sm text-text-secondary hover:bg-gray-100 rounded-lg transition-colors">Selanjutnya</button>
          </div>
        </div>
      </div>
      </template>
    </main>

    <footer class="py-6 text-center text-xs text-text-muted border-t border-border-light bg-bg-card">
      <p>&copy; 2024 MarketRadar. All rights reserved.</p>
    </footer>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { Chart, registerables } from 'chart.js'
import AppHeader from '../components/layout/AppHeader.vue'
import { useSearchStore } from '../stores/search'

Chart.register(...registerables)

const router = useRouter()
const searchStore = useSearchStore()
const chartCanvas = ref(null)
let chartInstance = null
let refreshInterval = null

const currentKeyword = computed(() => searchStore.currentSearch?.keyword || '')
const selectedTimeFilter = ref('24h')
const selectedSegment = ref('all')
const productSearch = ref('')
const lastRefresh = ref('')

const filterBySegment = (items) => {
  if (selectedSegment.value === 'all') return items
  return items.filter(p => {
    const price = typeof p.price === 'number' ? p.price : parseInt(String(p.price).replace(/[^\d]/g, '')) || 0
    if (selectedSegment.value === 'budget') return price < 150000
    if (selectedSegment.value === 'mid-range') return price >= 150000 && price <= 500000
    if (selectedSegment.value === 'premium') return price > 500000
    return true
  })
}

const products = computed(() => {
  if (searchStore.currentProducts.length > 0) {
    const filtered = filterBySegment(searchStore.currentProducts)
    return filtered.map((p, i) => ({
      ...p,
      price: `Rp ${p.price.toLocaleString('id-ID')}`,
      sold: p.sold || `${p.sold_count.toLocaleString('id-ID')} terjual`,
      title: p.title || p.name,
      product_url: p.product_url || p.shopee_url || '#',
      shop_url: p.shop_url || '#',
      original_url: p.original_url || p.shopee_url || '#',
      rating_raw: p.rating || 0,
      review_count: p.review_count || 0,
    }))
  }
  return []
})

const filteredMetrics = computed(() => {
  if (!searchStore.currentMetrics) return { total_products: 0, avg_price: 0, market_volume: '0', top_velocity: '0%' }
  if (selectedSegment.value === 'all') return searchStore.currentMetrics
  const filtered = filterBySegment(searchStore.currentProducts)
  const total = filtered.length
  const avg = total > 0 ? Math.round(filtered.reduce((s, p) => s + p.price, 0) / total) : 0
  const volume = filtered.reduce((s, p) => s + p.sold_count, 0)
  return {
    total_products: total,
    avg_price: avg,
    market_volume: String(volume),
    top_velocity: searchStore.currentMetrics.top_velocity,
  }
})

const metrics = computed(() => filteredMetrics.value)

const hasData = computed(() => searchStore.currentProducts.length > 0 || searchStore.currentMetrics !== null)
const hasChartData = computed(() => searchStore.currentChartData.length > 0)
const noProducts = computed(() => searchStore.currentProducts.length === 0 && searchStore.currentMetrics !== null)

const filteredChartData = computed(() => {
  const data = searchStore.currentChartData
  if (!data || data.length === 0) return []
  const filter = selectedTimeFilter.value
  let startIdx = 0
  if (filter === '1h') startIdx = Math.max(0, data.length - 1)
  else if (filter === '6h') startIdx = Math.max(0, data.length - 6)
  let sliced = data.slice(startIdx)

  if (selectedSegment.value !== 'all' && searchStore.currentProducts.length > 0) {
    const total = searchStore.currentProducts.length
    const filtered = filterBySegment(searchStore.currentProducts).length
    const ratio = filtered / total
    sliced = sliced.map(d => ({
      hour: d.hour,
      transactions: Math.round(d.transactions * ratio),
    }))
  }
  return sliced
})

const viewProduct = (product) => {
  router.push(`/product/${product.id}`)
}

const updateLastRefresh = () => {
  const now = new Date()
  lastRefresh.value = now.toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
}

const handleSync = async () => {
  if (!searchStore.currentSearch?.id) return
  try {
    await searchStore.syncSearch(searchStore.currentSearch.id)
    updateLastRefresh()
  } catch (e) {
    alert('Gagal sync data. Coba lagi.')
  }
}

const renderChart = async () => {
  await nextTick()
  if (!chartCanvas.value || !hasChartData.value) return

  if (chartInstance) {
    chartInstance.destroy()
  }

  const ctx = chartCanvas.value.getContext('2d')
  const chartData = filteredChartData.value

  chartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels: chartData.map(d => d.hour),
      datasets: [{
        label: 'Transaksi',
        data: chartData.map(d => d.transactions),
        borderColor: '#0D9488',
        backgroundColor: 'rgba(13, 148, 136, 0.1)',
        borderWidth: 2.5,
        fill: true,
        tension: 0.4,
        pointRadius: 3,
        pointBackgroundColor: '#ffffff',
        pointBorderColor: '#0D9488',
        pointBorderWidth: 2,
        pointHoverRadius: 6,
        pointHoverBorderWidth: 3,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: {
        intersect: false,
        mode: 'index',
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: '#0F172A',
          titleColor: '#F8FAFC',
          bodyColor: '#F8FAFC',
          padding: 12,
          cornerRadius: 8,
          displayColors: false,
          callbacks: {
            title: (items) => items[0].label,
            label: (item) => `${item.raw.toLocaleString('id-ID')} Transaksi`,
          }
        }
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: {
            color: '#94A3B8',
            font: { size: 11 },
            maxTicksLimit: 8,
          },
          border: { display: false },
        },
        y: {
          grid: { color: '#E2E8F0', drawBorder: false },
          ticks: {
            color: '#94A3B8',
            font: { size: 11 },
            callback: (val) => val >= 1000 ? (val / 1000) + 'K' : val,
          },
          border: { display: false },
        }
      }
    }
  })
  updateLastRefresh()
}

const startAutoRefresh = () => {
  stopAutoRefresh()
  refreshInterval = setInterval(async () => {
    if (searchStore.currentSearch?.id) {
      await searchStore.fetchHistory()
    }
  }, 60000)
}

const stopAutoRefresh = () => {
  if (refreshInterval) {
    clearInterval(refreshInterval)
    refreshInterval = null
  }
}

onMounted(async () => {
  if (!hasData.value) {
    await searchStore.fetchHistory()
    if (searchStore.searchHistory.length > 0) {
      await searchStore.openSearch(searchStore.searchHistory[0].id)
    }
  }
  if (hasChartData.value) {
    renderChart()
  }
  startAutoRefresh()
  watch(() => searchStore.currentChartData, () => {
    if (hasChartData.value) renderChart()
  }, { deep: true })
  watch(selectedTimeFilter, () => {
    if (hasChartData.value) renderChart()
  })
  watch(selectedSegment, () => {
    if (hasChartData.value) renderChart()
  })
})

onUnmounted(() => {
  stopAutoRefresh()
  if (chartInstance) {
    chartInstance.destroy()
    chartInstance = null
  }
})
</script>
