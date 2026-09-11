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

      <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
        <div class="bg-bg-card rounded-2xl border border-border-light p-6">
          <div class="aspect-square bg-gradient-to-br from-gray-100 to-gray-200 rounded-xl flex items-center justify-center">
            <svg class="w-24 h-24 text-gray-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
            </svg>
          </div>
        </div>

        <div class="bg-bg-card rounded-2xl border border-border-light p-8">
          <div class="flex items-center gap-2 mb-3">
            <span class="text-sm text-text-secondary uppercase tracking-wider">Kategori: Periferal Komputer</span>
          </div>
          <h1 class="text-3xl font-bold text-primary mb-4">Logitech G102 Lightsync RGB Gaming Mouse</h1>

          <div class="flex items-end gap-3 mb-6">
            <span class="text-4xl font-bold text-accent">Rp 189.000</span>
            <span class="text-lg text-text-muted line-through">Rp 229.000</span>
            <span class="px-2 py-0.5 bg-red-100 text-danger text-xs font-semibold rounded">-17%</span>
          </div>

          <p class="text-text-secondary mb-6 leading-relaxed">
            Sensor optik HERO 8K DPI. 6 tombol programmable. RGB LIGHTSYNC 16.8M warna. Switch mekanikal Omron 10 juta klik. Bobot 85g.
          </p>

          <div class="bg-[#F8F9FA] rounded-lg p-4 mb-6">
            <p class="text-xs text-text-muted mb-2 uppercase tracking-wider">Spesifikasi</p>
            <div class="grid grid-cols-2 gap-2 text-sm">
              <div><span class="text-text-muted">Sensor:</span> <span class="text-primary font-medium">HERO 8000 DPI</span></div>
              <div><span class="text-text-muted">Switch:</span> <span class="text-primary font-medium">Omron 20M Clicks</span></div>
              <div><span class="text-text-muted">Kabel:</span> <span class="text-primary font-medium">Braided 1.8m</span></div>
              <div><span class="text-text-muted">Berat:</span> <span class="text-primary font-medium">85g</span></div>
              <div><span class="text-text-muted">Polling:</span> <span class="text-primary font-medium">1000Hz</span></div>
              <div><span class="text-text-muted">Garansi:</span> <span class="text-primary font-medium">1 Tahun Resmi</span></div>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-6 mb-8 pb-8 border-b border-border-light">
            <div>
              <p class="text-sm text-text-secondary mb-1">Total Terjual (30 Hari)</p>
              <p class="text-2xl font-bold text-primary">1.423 unit</p>
            </div>
            <div>
              <p class="text-sm text-text-secondary mb-1">Rating</p>
              <div class="flex items-center gap-2">
                <svg class="w-5 h-5 text-amber-400 fill-current" viewBox="0 0 20 20">
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
                <span class="text-2xl font-bold text-primary">4.7</span>
                <span class="text-sm text-text-muted">(2.341 ulasan)</span>
              </div>
            </div>
          </div>

          <div class="flex gap-4">
            <button class="flex-1 bg-accent hover:bg-accent-hover text-white font-semibold py-3.5 px-6 rounded-xl transition-all flex items-center justify-center gap-2 shadow-sm hover:shadow-md">
              <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
              </svg>
              Kunjungi Toko
            </button>
            <button class="p-3.5 border border-border-color rounded-xl hover:bg-gray-50 transition-colors">
              <svg class="w-5 h-5 text-text-secondary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 5a2 2 0 012-2h10a2 2 0 012 2v16l-7-3.5L5 21V5z" />
              </svg>
            </button>
          </div>
        </div>
      </div>

      <div class="bg-bg-card rounded-2xl border border-border-light p-6 mb-8">
        <div class="flex items-center justify-between mb-5">
          <h2 class="text-lg font-bold text-primary">Fluktuasi Harga & Penjualan 30 Hari</h2>
          <div class="flex gap-2">
            <button v-for="period in ['7 Hari', '30 Hari', '90 Hari']" :key="period" @click="selectedPeriod = period"
              class="px-4 py-1.5 text-sm rounded-lg transition-all"
              :class="selectedPeriod === period ? 'bg-accent text-white' : 'bg-[#F8F9FA] text-text-secondary hover:bg-gray-100'"
            >{{ period }}</button>
          </div>
        </div>

        <div class="relative h-72 bg-gradient-to-b from-accent/5 to-transparent rounded-xl overflow-hidden">
          <div class="absolute inset-0">
            <svg class="absolute inset-0 w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
              <line x1="0" y1="25" x2="100" y2="25" stroke="#E2E8F0" stroke-width="0.5" stroke-dasharray="2,2"/>
              <line x1="0" y1="50" x2="100" y2="50" stroke="#E2E8F0" stroke-width="0.5" stroke-dasharray="2,2"/>
              <line x1="0" y1="75" x2="100" y2="75" stroke="#E2E8F0" stroke-width="0.5" stroke-dasharray="2,2"/>
              <!-- Smooth curve area fill -->
              <path d="M0,85 Q4,83 8,80 T16,78 T24,72 T32,68 T36,62 Q38,56 40,50 T48,48 Q50,52 52,58 T56,42 Q58,36 60,30 T68,45 Q70,52 72,48 T80,22 Q82,18 84,20 T92,18 Q94,14 96,16 T100,20 L100,100 L0,100 Z" fill="url(#detailGrad)" opacity="0.3"/>
              <!-- Smooth curve line -->
              <path d="M0,85 Q4,83 8,80 T16,78 T24,72 T32,68 T36,62 Q38,56 40,50 T48,48 Q50,52 52,58 T56,42 Q58,36 60,30 T68,45 Q70,52 72,48 T80,22 Q82,18 84,20 T92,18 Q94,14 96,16 T100,20" fill="none" stroke="#0D9488" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
              <defs>
                <linearGradient id="detailGrad" x1="0%" y1="0%" x2="0%" y2="100%">
                  <stop offset="0%" stop-color="#0D9488" stop-opacity="0.4"/>
                  <stop offset="100%" stop-color="#0D9488" stop-opacity="0"/>
                </linearGradient>
              </defs>
            </svg>
            <!-- Data points -->
            <div class="absolute left-[0%] bottom-[15%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[16%] bottom-[22%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[32%] bottom-[32%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[40%] bottom-[50%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[48%] bottom-[52%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[56%] bottom-[58%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[64%] bottom-[55%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[72%] bottom-[52%] w-3 h-3 bg-white rounded-full border-2 border-accent shadow-md"></div>
            <div class="absolute left-[80%] bottom-[78%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[92%] bottom-[82%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
          </div>
          <!-- Tooltip -->
          <div class="absolute left-[60%] bottom-[62%] transform -translate-x-1/2 mb-4">
            <div class="bg-primary text-white text-xs px-3 py-2 rounded-lg shadow-lg whitespace-nowrap">15 Hari Lalu: Rp 189.000 | 64 unit</div>
            <div class="w-2 h-2 bg-primary transform rotate-45 mx-auto -mt-1"></div>
          </div>
        </div>
        <div class="flex justify-between mt-3 text-xs text-text-muted">
          <span>1 Nov</span><span>8 Nov</span><span>15 Nov</span><span>22 Nov</span><span>30 Nov</span>
        </div>
      </div>

      <div class="bg-bg-card rounded-2xl border border-border-light overflow-hidden">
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
                <td class="px-6 py-4"><p class="text-sm font-medium text-primary">{{ c.name }}</p><p class="text-xs text-text-muted">{{ c.sku }}</p></td>
                <td class="px-6 py-4 text-sm text-primary">{{ c.seller }}</td>
                <td class="px-6 py-4 text-sm font-semibold text-accent">{{ c.price }}</td>
                <td class="px-6 py-4"><div class="flex items-center gap-1"><svg class="w-4 h-4 text-amber-400 fill-current" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" /></svg><span class="text-sm text-primary">{{ c.rating }}</span><span class="text-xs text-text-muted">({{ c.reviews }})</span></div></td>
                <td class="px-6 py-4 text-sm text-primary">{{ c.monthlySold }}</td>
              </tr>
            </tbody>
          </table>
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
import AppHeader from '../components/layout/AppHeader.vue'

const selectedPeriod = ref('30 Hari')

const competitors = ref([
  { id: 1, name: 'Fantech HG11 Lucia Gaming Headset', sku: 'SKU: FT-HG11-BLK', seller: 'Fantech Official', price: 'Rp 285.000', rating: '4.8', reviews: '1.892', monthlySold: '1.150' },
  { id: 2, name: 'NYK Nemesis G9 RGB Gaming Mouse', sku: 'SKU: NYK-G9-RED', seller: 'NYK Store ID', price: 'Rp 125.000', rating: '4.5', reviews: '3.421', monthlySold: '980' },
  { id: 3, name: 'VortexSeries GM200 Gaming Mouse', sku: 'SKU: VS-GM200-WHT', seller: 'Vortex Official', price: 'Rp 175.000', rating: '4.6', reviews: '892', monthlySold: '1.620' }
])
</script>
