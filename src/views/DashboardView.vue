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
          <p class="text-3xl font-bold text-primary mb-1">45.280</p>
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
          <p class="text-3xl font-bold text-primary mb-1">Rp 185.000</p>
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
          <p class="text-3xl font-bold text-primary mb-1">1.2M Unit</p>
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
          <p class="text-3xl font-bold text-accent mb-1">+24.5%</p>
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
          </div>
        </div>

        <div class="relative h-72 bg-gradient-to-b from-accent/5 to-transparent rounded-xl overflow-hidden">
          <div class="absolute inset-0">
            <svg class="absolute inset-0 w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
              <line x1="0" y1="25" x2="100" y2="25" stroke="#E2E8F0" stroke-width="0.5" stroke-dasharray="2,2"/>
              <line x1="0" y1="50" x2="100" y2="50" stroke="#E2E8F0" stroke-width="0.5" stroke-dasharray="2,2"/>
              <line x1="0" y1="75" x2="100" y2="75" stroke="#E2E8F0" stroke-width="0.5" stroke-dasharray="2,2"/>
              <!-- Smooth curve area fill -->
              <path d="M0,88 Q4,86 8,84 T16,82 T24,76 T32,78 T36,68 Q38,58 40,52 T48,56 Q50,62 52,68 T56,46 Q58,38 60,32 T68,50 Q70,58 72,52 T80,20 Q82,16 84,18 T92,16 Q94,14 96,18 T100,22 L100,100 L0,100 Z" fill="url(#dashGrad)" opacity="0.3"/>
              <!-- Smooth curve line -->
              <path d="M0,88 Q4,86 8,84 T16,82 T24,76 T32,78 T36,68 Q38,58 40,52 T48,56 Q50,62 52,68 T56,46 Q58,38 60,32 T68,50 Q70,58 72,52 T80,20 Q82,16 84,18 T92,16 Q94,14 96,18 T100,22" fill="none" stroke="#0D9488" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
              <defs>
                <linearGradient id="dashGrad" x1="0%" y1="0%" x2="0%" y2="100%">
                  <stop offset="0%" stop-color="#0D9488" stop-opacity="0.4"/>
                  <stop offset="100%" stop-color="#0D9488" stop-opacity="0"/>
                </linearGradient>
              </defs>
            </svg>
            <!-- Data points -->
            <div class="absolute left-[0%] bottom-[12%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[16%] bottom-[18%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[32%] bottom-[22%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[40%] bottom-[48%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[52%] bottom-[32%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[64%] bottom-[50%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[72%] bottom-[48%] w-3 h-3 bg-white rounded-full border-2 border-accent shadow-md"></div>
            <div class="absolute left-[80%] bottom-[80%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
            <div class="absolute left-[92%] bottom-[84%] w-2 h-2 bg-white rounded-full border-2 border-accent shadow-sm"></div>
          </div>
          <!-- Tooltip -->
          <div class="absolute left-[72%] bottom-[54%] transform -translate-x-1/2 mb-4">
            <div class="bg-primary text-white text-xs px-3 py-2 rounded-lg shadow-lg whitespace-nowrap">18:00 - 84.5K Transaksi</div>
            <div class="w-2 h-2 bg-primary transform rotate-45 mx-auto -mt-1"></div>
          </div>
        </div>
        <div class="flex justify-between mt-3 text-xs text-text-muted">
          <span>00:00</span><span>04:00</span><span>08:00</span><span>12:00</span><span>16:00</span><span class="text-accent font-semibold">18:00</span><span>20:00</span><span>24:00</span>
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
          <table class="w-full">
            <thead class="bg-[#F8F9FA]">
              <tr>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Foto</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Nama Produk</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Harga</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Terjual</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Velocity</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Aksi</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-border-light">
              <tr v-for="product in products" :key="product.id" class="hover:bg-[#F8F9FA] transition-colors">
                <td class="px-6 py-4">
                  <div class="w-12 h-12 bg-gray-100 rounded-lg flex items-center justify-center">
                    <svg class="w-5 h-5 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                    </svg>
                  </div>
                </td>
                <td class="px-6 py-4">
                  <p class="text-sm font-medium text-primary">{{ product.name }}</p>
                  <p class="text-xs text-text-muted mt-0.5">{{ product.sku }}</p>
                </td>
                <td class="px-6 py-4"><p class="text-sm font-semibold text-primary">{{ product.price }}</p></td>
                <td class="px-6 py-4"><p class="text-sm text-primary">{{ product.sold }}</p></td>
                <td class="px-6 py-4">
                  <span class="px-2.5 py-1 bg-accent-lighter text-accent text-xs font-medium rounded-full">{{ product.velocity }}</span>
                </td>
                <td class="px-6 py-4">
                  <button @click="viewProduct(product)" class="px-4 py-2 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-lg transition-all">Lihat Detail</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="px-6 py-4 border-t border-border-light flex items-center justify-between">
          <p class="text-sm text-text-secondary">Menampilkan 1-5 dari 45.280 produk</p>
          <div class="flex items-center gap-2">
            <button class="px-3 py-1.5 text-sm text-text-secondary hover:bg-gray-100 rounded-lg transition-colors">Sebelumnya</button>
            <button class="px-3 py-1.5 text-sm bg-accent text-white rounded-lg">1</button>
            <button class="px-3 py-1.5 text-sm text-text-secondary hover:bg-gray-100 rounded-lg transition-colors">2</button>
            <button class="px-3 py-1.5 text-sm text-text-secondary hover:bg-gray-100 rounded-lg transition-colors">3</button>
            <button class="px-3 py-1.5 text-sm text-text-secondary hover:bg-gray-100 rounded-lg transition-colors">Selanjutnya</button>
          </div>
        </div>
      </div>
    </main>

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

const currentKeyword = computed(() => searchStore.currentSearch?.keyword || 'Mouse Gaming')
const selectedTimeFilter = ref('24h')
const productSearch = ref('')

const products = ref([
  { id: 1, name: 'Logitech G102 Lightsync RGB Gaming Mouse', sku: 'SKU: LG-G102-BLK', price: 'Rp 189.000', sold: '14.280', velocity: '+28.4%/jam' },
  { id: 2, name: 'Rexus Wireless Silent Click Rechargeable Daxa M60', sku: 'SKU: RX-DAXA-60', price: 'Rp 145.000', sold: '8.940', velocity: '+19.2%/jam' },
  { id: 3, name: 'OEX Mechanical Keyboard Hot-Swappable Red Switch', sku: 'SKU: OEX-KB65-RED', price: 'Rp 325.000', sold: '5.120', velocity: '+15.8%/jam' },
  { id: 4, name: 'Baseus LED Display Fast Charging Power Bank 10000mAh', sku: 'SKU: BS-PB10K-DSP', price: 'Rp 195.000', sold: '21.450', velocity: '+31.0%/jam' },
  { id: 5, name: 'Vention USB-C Hub 7-in-1 Aluminium 4K HDMI', sku: 'SKU: VT-HUB7A-GRY', price: 'Rp 225.000', sold: '18.300', velocity: '+22.4%/jam' },
])

const viewProduct = (product) => {
  router.push(`/product/${product.id}`)
}
</script>
