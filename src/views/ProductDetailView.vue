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
        <div class="bg-bg-card rounded-2xl border border-border-light p-6">
          <div class="aspect-square bg-gradient-to-br from-gray-100 to-gray-200 rounded-xl flex items-center justify-center">
            <img v-if="product.image_url" :src="product.image_url" :alt="product.name" class="w-full h-full object-contain p-4" />
            <svg v-else class="w-24 h-24 text-gray-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
            </svg>
          </div>
        </div>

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
          </div>

          <div class="flex gap-4">
            <a v-if="product.shopee_url" :href="product.shopee_url" target="_blank" class="flex-1 bg-accent hover:bg-accent-hover text-white font-semibold py-3.5 px-6 rounded-xl transition-all flex items-center justify-center gap-2 shadow-sm hover:shadow-md">
              <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
              </svg>
              Kunjungi Toko
            </a>
            <button v-else class="flex-1 bg-accent text-white font-semibold py-3.5 px-6 rounded-xl flex items-center justify-center gap-2 opacity-50 cursor-not-allowed">
              <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
              </svg>
              Kunjungi Toko
            </button>
          </div>
        </div>
      </div>

      <!-- Competitors -->
      <div class="bg-bg-card rounded-2xl border border-border-light overflow-hidden" v-if="competitors.length > 0">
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
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Terjual/Bln</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-border-light">
              <tr v-for="c in competitors" :key="c.id" class="hover:bg-[#F8F9FA] transition-colors">
                <td class="px-6 py-4"><p class="text-sm font-medium text-primary">{{ c.name }}</p></td>
                <td class="px-6 py-4 text-sm text-primary">{{ c.shop_name }}</td>
                <td class="px-6 py-4 text-sm font-semibold text-accent">Rp {{ c.price.toLocaleString('id-ID') }}</td>
                <td class="px-6 py-4"><div class="flex items-center gap-1"><svg class="w-4 h-4 text-amber-400 fill-current" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" /></svg><span class="text-sm text-primary">{{ c.rating }}</span></div></td>
                <td class="px-6 py-4 text-sm text-primary">{{ c.sold_count.toLocaleString('id-ID') }}</td>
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
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import AppHeader from '../components/layout/AppHeader.vue'
import api from '../services/api'

const route = useRoute()
const selectedPeriod = ref('30 Hari')

const product = ref(null)
const competitors = ref([])
const isLoading = ref(true)
const error = ref(null)

onMounted(async () => {
  const id = route.params.id
  try {
    const [productRes, competitorsRes] = await Promise.all([
      api.get(`/products/${id}`),
      api.get(`/products/${id}/competitors`),
    ])
    product.value = productRes.data
    competitors.value = competitorsRes.data
  } catch (e) {
    error.value = e.response?.data?.detail || 'Gagal memuat data produk'
  } finally {
    isLoading.value = false
  }
})
</script>
