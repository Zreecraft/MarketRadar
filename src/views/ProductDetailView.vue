<template>
  <div class="min-h-screen flex flex-col bg-bg-main">
    <AppHeader />
    
    <main class="flex-1 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8">
      <!-- Back Button -->
      <router-link 
        to="/dashboard" 
        class="inline-flex items-center gap-2 text-sm text-text-secondary hover:text-accent transition-colors mb-6"
      >
        <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
        </svg>
        Kembali ke Dasbor
      </router-link>

      <!-- Product Header Section -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
        <!-- Left: Product Image & Info -->
        <div class="bg-bg-card rounded-2xl border border-border-light overflow-hidden">
          <!-- Badge -->
          <div class="p-6 pb-0">
            <span class="inline-block px-3 py-1 bg-accent text-white text-xs font-semibold rounded-full">
              BEST SELLER
            </span>
          </div>
          
          <!-- Product Image -->
          <div class="p-6">
            <div class="aspect-square bg-gradient-to-br from-gray-100 to-gray-200 rounded-xl overflow-hidden">
              <div class="w-full h-full flex items-center justify-center">
                <svg class="w-24 h-24 text-gray-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
              </div>
            </div>
          </div>
        </div>

        <!-- Right: Product Details -->
        <div class="bg-bg-card rounded-2xl border border-border-light p-8">
          <!-- Category & Verified -->
          <div class="flex items-center justify-between mb-4">
            <span class="text-sm text-text-secondary uppercase tracking-wider">Kategori: Periferal Komputer</span>
            <span class="inline-flex items-center gap-1 px-2.5 py-1 bg-accent-lighter text-accent text-xs font-medium rounded-full">
              <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              Terverifikasi
            </span>
          </div>

          <!-- Product Name -->
          <h1 class="text-3xl font-bold text-primary mb-4">Ergonomic Wireless Mouse Pro</h1>

          <!-- Price -->
          <div class="flex items-end gap-3 mb-6">
            <span class="text-4xl font-bold text-accent">Rp 249.000</span>
            <span class="text-lg text-text-muted line-through mb-1">Rp 329.000</span>
            <span class="px-2 py-0.5 bg-red-100 text-danger text-xs font-semibold rounded mb-1">Hemat 24%</span>
          </div>

          <!-- Description -->
          <p class="text-text-secondary mb-8 leading-relaxed">
            Dirancang khusus untuk kenyamanan maksimal penggunaan jangka panjang. Dilengkapi sensor optik presisi tinggi, konektivitas dual-mode (Bluetooth & 2.4GHz), serta baterai tahan hingga 90 hari dalam sekali pengisian.
          </p>

          <!-- Stats -->
          <div class="grid grid-cols-2 gap-6 mb-8 pb-8 border-b border-border-light">
            <div>
              <p class="text-sm text-text-secondary mb-1">Total Terjual (30 Hari)</p>
              <p class="text-2xl font-bold text-primary">1.420 unit</p>
            </div>
            <div>
              <p class="text-sm text-text-secondary mb-1">Rating Toko</p>
              <div class="flex items-center gap-2">
                <svg class="w-5 h-5 text-amber-400 fill-current" viewBox="0 0 20 20">
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
                <span class="text-2xl font-bold text-primary">4.9</span>
              </div>
            </div>
          </div>

          <!-- Action Buttons -->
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

      <!-- Price & Sales Fluctuation Chart -->
      <div class="bg-bg-card rounded-2xl border border-border-light p-6 mb-8">
        <div class="flex items-center justify-between mb-6">
          <div>
            <h2 class="text-lg font-bold text-primary">Fluktuasi Harga & Penjualan 30 Hari Terakhir</h2>
            <p class="text-sm text-text-secondary">Analisis tren korelasi antara perubahan harga jual dan volume transaksi harian.</p>
          </div>
          <div class="flex gap-2">
            <button
              v-for="period in ['7 Hari', '30 Hari', '90 Hari']"
              :key="period"
              @click="selectedPeriod = period"
              class="px-4 py-2 text-sm rounded-lg transition-all"
              :class="selectedPeriod === period 
                ? 'bg-accent text-white' 
                : 'bg-[#F8F9FA] text-text-secondary hover:bg-gray-100'"
            >
              {{ period }}
            </button>
          </div>
        </div>
        
        <!-- Chart -->
        <div class="relative h-64 bg-gradient-to-b from-accent/5 to-transparent rounded-xl overflow-hidden">
          <div class="absolute inset-0 flex items-end justify-between px-4 pb-8">
            <!-- Area fill -->
            <svg class="absolute inset-0 w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
              <path d="M0,85 Q10,80 20,75 T40,65 T60,50 T80,35 T100,30 L100,100 L0,100 Z" fill="url(#detailGradient)" opacity="0.3"/>
              <path d="M0,85 Q10,80 20,75 T40,65 T60,50 T80,35 T100,30" fill="none" stroke="#0D9488" stroke-width="2"/>
              <defs>
                <linearGradient id="detailGradient" x1="0%" y1="0%" x2="0%" y2="100%">
                  <stop offset="0%" stop-color="#0D9488" stop-opacity="0.4"/>
                  <stop offset="100%" stop-color="#0D9488" stop-opacity="0"/>
                </linearGradient>
              </defs>
            </svg>
            
            <!-- Data points -->
            <div class="absolute left-[0%] bottom-[15%] w-3 h-3 bg-accent rounded-full border-2 border-white shadow-sm"></div>
            <div class="absolute left-[20%] bottom-[25%] w-3 h-3 bg-accent rounded-full border-2 border-white shadow-sm"></div>
            <div class="absolute left-[40%] bottom-[35%] w-3 h-3 bg-accent rounded-full border-2 border-white shadow-sm"></div>
            <div class="absolute left-[60%] bottom-[50%] w-3 h-3 bg-white rounded-full border-3 border-accent shadow-md ring-4 ring-accent/20"></div>
            <div class="absolute left-[80%] bottom-[65%] w-3 h-3 bg-accent rounded-full border-2 border-white shadow-sm"></div>
            <div class="absolute left-[100%] bottom-[70%] w-3 h-3 bg-accent rounded-full border-2 border-white shadow-sm"></div>
          </div>
          
          <!-- Tooltip -->
          <div class="absolute left-[60%] bottom-[55%] transform -translate-x-1/2 mb-4">
            <div class="bg-primary text-white text-xs px-3 py-2 rounded-lg shadow-lg whitespace-nowrap">
              <p class="font-semibold">15 Hari Terakhir</p>
              <p>Harga: Rp 249.000 | Terjual: 64 unit</p>
            </div>
            <div class="w-2 h-2 bg-primary transform rotate-45 mx-auto -mt-1"></div>
          </div>
        </div>
        
        <!-- X-axis labels -->
        <div class="flex justify-between mt-4 text-xs text-text-muted">
          <span>1 Nov</span>
          <span>8 Nov</span>
          <span>15 Nov</span>
          <span>22 Nov</span>
          <span>30 Nov</span>
        </div>
      </div>

      <!-- Competitor Comparison -->
      <div class="bg-bg-card rounded-2xl border border-border-light overflow-hidden">
        <div class="p-6 border-b border-border-light">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-lg font-bold text-primary">Perbandingan Produk Pesaing Terdekat</h2>
              <p class="text-sm text-text-secondary">Analisis harga, rating, dan performa 3 kompetitor teratas di kategori serupa.</p>
            </div>
            <button class="text-sm text-accent hover:text-accent-hover font-medium flex items-center gap-1">
              Lihat Semua Pesaing
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
              </svg>
            </button>
          </div>
        </div>
        
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead class="bg-[#F8F9FA]">
              <tr>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">NAMA PRODUK PESAING</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">TOKO / SELLER</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">HARGA</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">RATING</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">TERJUAL / BLN</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">AKSI</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-border-light">
              <tr v-for="competitor in competitors" :key="competitor.id" class="hover:bg-[#F8F9FA] transition-colors">
                <td class="px-6 py-4">
                  <div class="flex items-center gap-3">
                    <div class="w-12 h-12 bg-gray-100 rounded-lg overflow-hidden">
                      <div class="w-full h-full bg-gradient-to-br from-gray-200 to-gray-300"></div>
                    </div>
                    <div>
                      <p class="text-sm font-medium text-primary">{{ competitor.name }}</p>
                      <p class="text-xs text-text-muted">SKU: {{ competitor.sku }}</p>
                    </div>
                  </div>
                </td>
                <td class="px-6 py-4">
                  <p class="text-sm text-primary">{{ competitor.seller }}</p>
                </td>
                <td class="px-6 py-4">
                  <p class="text-sm font-semibold text-accent">{{ competitor.price }}</p>
                </td>
                <td class="px-6 py-4">
                  <div class="flex items-center gap-1.5">
                    <svg class="w-4 h-4 text-amber-400 fill-current" viewBox="0 0 20 20">
                      <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                    </svg>
                    <span class="text-sm font-medium text-primary">{{ competitor.rating }}</span>
                  </div>
                </td>
                <td class="px-6 py-4">
                  <p class="text-sm text-primary">{{ competitor.monthlySold }}</p>
                </td>
                <td class="px-6 py-4">
                  <button class="p-2 text-text-secondary hover:text-accent hover:bg-accent-lighter rounded-lg transition-all">
                    <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                    </svg>
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </main>

    <!-- Footer -->
    <footer class="py-6 mt-8 text-center text-xs text-text-muted border-t border-border-light bg-bg-card">
      <p>&copy; 2024 MarketRadar. All rights reserved.</p>
    </footer>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import AppHeader from '../components/layout/AppHeader.vue'

const selectedPeriod = ref('30 Hari')

const competitors = ref([
  {
    id: 1,
    name: 'LogiMaster Silent Click Ergo',
    sku: 'LM-992-W',
    seller: 'TechZone Official',
    price: 'Rp 265.000',
    rating: '4.8',
    monthlySold: '1.150 unit'
  },
  {
    id: 2,
    name: 'AeroSwift Vertical Mouse X',
    sku: 'AS-VT-204',
    seller: 'Gadget Store ID',
    price: 'Rp 235.000',
    rating: '4.7',
    monthlySold: '980 unit'
  },
  {
    id: 3,
    name: 'Nexus GO Wireless 2024',
    sku: 'NEX-GO-88',
    seller: 'Nexus Nusantara',
    price: 'Rp 219.000',
    rating: '4.6',
    monthlySold: '1.620 unit'
  }
])
</script>
