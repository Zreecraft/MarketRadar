<template>
  <div class="min-h-screen flex flex-col bg-bg-main">
    <AppHeader />

    <main class="flex-1 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8">
      <router-link to="/dashboard" class="inline-flex items-center gap-2 text-sm text-text-secondary hover:text-accent transition-colors mb-6">
        <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
        </svg>
        Kembali ke Dasbor
      </router-link>

      <!-- Loading -->
      <div v-if="isLoading" class="flex flex-col items-center justify-center py-20">
        <svg class="animate-spin w-10 h-10 text-accent mb-4" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
        <p class="text-text-secondary">Memuat data produk...</p>
      </div>

      <!-- Error -->
      <div v-else-if="error" class="bg-bg-card rounded-2xl border border-border-light p-12 text-center">
        <div class="w-16 h-16 mx-auto mb-4 bg-red-50 rounded-full flex items-center justify-center">
          <svg class="w-8 h-8 text-danger" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
        </div>
        <h3 class="text-lg font-semibold text-primary mb-2">Gagal Memuat Data</h3>
        <p class="text-sm text-text-secondary">{{ error }}</p>
      </div>

      <!-- Product Detail -->
      <template v-else-if="product">
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
        <!-- Image -->
        <div class="bg-bg-card rounded-2xl border border-border-light p-6">
          <div class="aspect-square bg-gradient-to-br from-gray-100 to-gray-200 rounded-xl flex items-center justify-center overflow-hidden">
            <img
              :src="product.image_url"
              :alt="product.name"
              referrerpolicy="no-referrer"
              class="w-full h-full object-cover"
              @error="(e) => { e.target.src = 'https://images.unsplash.com/photo-1609592807967-0af6d77e48b1?w=800&q=80'; }"
            />
          </div>
        </div>

        <!-- Info -->
        <div class="bg-bg-card rounded-2xl border border-border-light p-8">
          <h1 class="text-3xl font-bold text-primary mb-4">{{ product.name }}</h1>

          <div class="flex items-end gap-3 mb-6">
            <span class="text-4xl font-bold text-accent">Rp {{ product.price.toLocaleString('id-ID') }}</span>
          </div>

          <div class="grid grid-cols-2 gap-6 mb-8 pb-8 border-b border-border-light">
            <div>
              <p class="text-sm text-text-secondary mb-1">Total Terjual</p>
              <p class="text-2xl font-bold text-primary">{{ product.sold_count.toLocaleString('id-ID') }} unit</p>
            </div>
            <div>
              <p class="text-sm text-text-secondary mb-1">Rating</p>
              <div class="flex items-center gap-2">
                <svg class="w-5 h-5 text-amber-400 fill-current" viewBox="0 0 20 20">
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
                <span class="text-2xl font-bold text-primary">{{ product.rating }}</span>
                <span class="text-sm text-text-muted">({{ product.review_count.toLocaleString('id-ID') }} ulasan)</span>
              </div>
            </div>
            <div>
              <p class="text-sm text-text-secondary mb-1">Toko</p>
              <p class="text-lg font-semibold text-primary">{{ product.shop_name }}</p>
            </div>
            <div>
              <p class="text-sm text-text-secondary mb-1">Velocity</p>
              <span class="px-3 py-1.5 bg-accent-lighter text-accent text-sm font-semibold rounded-full">{{ product.velocity }}</span>
            </div>
          </div>

          <div class="flex gap-3">
            <a
              :href="product.product_url || product.original_url"
              target="_blank"
              rel="noopener noreferrer"
              class="flex-1 bg-accent hover:bg-accent-hover text-white font-semibold py-3.5 px-6 rounded-xl transition-all flex items-center justify-center gap-2 shadow-sm hover:shadow-md"
            >
              <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
              </svg>
              Kunjungi Produk Asli
            </a>
            <a
              v-if="product.shop_url"
              :href="product.shop_url"
              target="_blank"
              rel="noopener noreferrer"
              class="px-6 py-3.5 border-2 border-accent text-accent hover:bg-accent-lighter font-semibold rounded-xl transition-all flex items-center justify-center gap-2"
            >
              <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
              </svg>
              Kunjungi Toko
            </a>
          </div>
        </div>
      </div>

      <!-- Chart Velocity -->
      <div class="bg-bg-card rounded-2xl border border-border-light p-6 mb-8">
        <div class="flex items-center justify-between mb-6">
          <div>
            <h2 class="text-lg font-bold text-primary">Grafik Tren Penjualan</h2>
            <p class="text-sm text-text-secondary">Aktivitas transaksi produk dalam 24 jam terakhir.</p>
          </div>
          <div class="flex items-center gap-2 px-3 py-1.5 bg-accent-lighter rounded-full">
            <span class="w-2 h-2 bg-accent rounded-full animate-pulse"></span>
            <span class="text-xs text-accent font-medium">Live</span>
          </div>
        </div>
        <div class="h-72 bg-gradient-to-b from-accent/5 to-transparent rounded-xl p-2">
          <canvas ref="chartCanvas"></canvas>
        </div>
      </div>

      <!-- Deskripsi Produk -->
      <div class="bg-bg-card rounded-2xl border border-border-light p-6 mb-8" v-if="product.description">
        <h2 class="text-lg font-bold text-primary mb-3">Deskripsi Produk</h2>
        <p class="text-sm text-text-secondary leading-relaxed whitespace-pre-line">{{ product.description }}</p>
      </div>

      <!-- Competitors -->
      <div class="bg-bg-card rounded-2xl border border-border-light overflow-hidden mb-8" v-if="competitors.length > 0">
        <div class="p-6 border-b border-border-light">
          <h2 class="text-lg font-bold text-primary">Perbandingan Pesaing</h2>
          <p class="text-sm text-text-secondary">Harga, rating, dan performa kompetitor terdekat.</p>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead class="bg-[#F8F9FA]">
              <tr>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Produk</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Toko</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Harga</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Rating</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Terjual</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Aksi</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-border-light">
              <tr v-for="c in competitors" :key="c.id" class="hover:bg-[#F8F9FA] transition-colors">
                <td class="px-6 py-4">
                  <div class="flex items-center gap-3">
                    <div class="w-10 h-10 bg-gray-100 rounded-lg flex items-center justify-center overflow-hidden flex-shrink-0">
                      <img v-if="c.image_url" :src="c.image_url" :alt="c.name" referrerpolicy="no-referrer" class="w-full h-full object-cover" @error="(e) => e.target.style.display='none'" />
                    </div>
                    <p class="text-sm font-medium text-primary max-w-[200px] truncate" :title="c.name">{{ c.name }}</p>
                  </div>
                </td>
                <td class="px-6 py-4 text-sm text-primary">{{ c.shop_name }}</td>
                <td class="px-6 py-4 text-sm font-semibold text-accent">Rp {{ c.price.toLocaleString('id-ID') }}</td>
                <td class="px-6 py-4">
                  <div class="flex items-center gap-1">
                    <svg class="w-4 h-4 text-amber-400 fill-current" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" /></svg>
                    <span class="text-sm text-primary">{{ c.rating }}</span>
                    <span class="text-xs text-text-muted">({{ c.review_count }})</span>
                  </div>
                </td>
                <td class="px-6 py-4 text-sm text-primary">{{ c.sold_count.toLocaleString('id-ID') }}</td>
                <td class="px-6 py-4">
                  <router-link
                    :to="'/products/' + c.id"
                    class="text-accent hover:text-accent-hover text-sm font-semibold transition-colors"
                  >
                    Lihat Detail
                  </router-link>
                </td>
              </tr>
            </tbody>
          </table>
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
import { ref, onMounted, nextTick, watch } from 'vue'
import { useRoute } from 'vue-router'
import { Chart, registerables } from 'chart.js'
import AppHeader from '../components/layout/AppHeader.vue'
import api from '../services/api'

Chart.register(...registerables)

const route = useRoute()
const chartCanvas = ref(null)
let chartInstance = null

const product = ref(null)
const competitors = ref([])
const chartData = ref([])
const isLoading = ref(true)
const error = ref(null)

const renderChart = async () => {
  await nextTick()
  if (!chartCanvas.value || chartData.value.length === 0) return

  if (chartInstance) chartInstance.destroy()

  const ctx = chartCanvas.value.getContext('2d')

  chartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels: chartData.value.map(d => d.hour),
      datasets: [{
        label: 'Transaksi',
        data: chartData.value.map(d => d.transactions),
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
      interaction: { intersect: false, mode: 'index' },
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
          ticks: { color: '#94A3B8', font: { size: 11 }, maxTicksLimit: 8 },
          border: { display: false },
        },
        y: {
          beginAtZero: true,
          grid: { color: '#E2E8F0', drawBorder: false },
          ticks: {
            color: '#94A3B8', font: { size: 11 },
            callback: (val) => val >= 1000 ? (val / 1000) + 'K' : val,
          },
          border: { display: false },
        }
      }
    }
  })
}

watch(() => route.params.id, async (newId) => {
  if (!newId) return
  isLoading.value = true
  error.value = null
  try {
    const res = await api.get(`/products/${newId}`)
    product.value = res.data.product
    chartData.value = res.data.chart_data || []
    competitors.value = res.data.competitors || []
  } catch (e) {
    error.value = e.response?.data?.detail || 'Gagal memuat data produk'
  } finally {
    isLoading.value = false
  }
  await nextTick()
  await nextTick()
  renderChart()
})

onMounted(async () => {
  const id = route.params.id
  try {
    const res = await api.get(`/products/${id}`)
    product.value = res.data.product
    chartData.value = res.data.chart_data || []
    competitors.value = res.data.competitors || []
  } catch (e) {
    error.value = e.response?.data?.detail || 'Gagal memuat data produk'
  } finally {
    isLoading.value = false
  }
  await nextTick()
  await nextTick()
  renderChart()
})
</script>
