<template>
  <div class="min-h-screen flex flex-col bg-bg-main">
    <AppHeader />

    <main class="flex-1 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8 flex flex-col">
      <div class="w-full flex-1" :class="reports.length <= 5 ? 'flex flex-col justify-center' : ''">
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
          <div>
            <h1 class="text-3xl font-bold text-primary mb-2">Manajemen Laporan</h1>
            <p class="text-text-secondary">Kelola dan unduh riwayat analisis pasar dalam format Excel.</p>
          </div>
          <button class="px-5 py-2.5 bg-accent hover:bg-accent-hover text-white font-semibold rounded-xl transition-all flex items-center gap-2 shadow-sm hover:shadow-md">
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
            </svg>
            Buat Laporan Baru
          </button>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
          <div class="bg-bg-card rounded-xl border border-border-light p-6">
            <div class="flex items-center justify-between mb-4">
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
          <div class="bg-bg-card rounded-xl border border-border-light p-6">
            <div class="flex items-center justify-between mb-4">
              <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Penyimpanan</p>
              <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4" />
                </svg>
              </div>
            </div>
            <p class="text-3xl font-bold text-primary">{{ totalStorage }}</p>
            <div class="mt-2"><div class="h-1.5 bg-gray-200 rounded-full overflow-hidden"><div class="h-full bg-accent rounded-full" :style="{ width: storagePercentage + '%' }"></div></div></div>
          </div>
          <div class="bg-bg-card rounded-xl border border-border-light p-6">
            <div class="flex items-center justify-between mb-4">
              <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Format</p>
              <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
            </div>
            <p class="text-3xl font-bold text-primary">.XLSX</p>
            <p class="text-xs text-accent mt-1">Kompatibel Office & Sheets</p>
          </div>
        </div>

        <div v-if="reports.length > 0" class="bg-bg-card rounded-xl border border-border-light overflow-hidden">
          <div class="p-6 border-b border-border-light flex items-center justify-between">
            <h2 class="text-lg font-bold text-primary">Riwayat Laporan</h2>
          </div>
          <div class="overflow-x-auto">
            <table class="w-full">
              <thead class="bg-[#F8F9FA]">
                <tr>
                  <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Nama Laporan</th>
                  <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Tanggal</th>
                  <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Ukuran</th>
                  <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Aksi</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-border-light">
                <tr v-for="report in reports" :key="report.id" class="hover:bg-[#F8F9FA] transition-colors">
                  <td class="px-6 py-4">
                    <div class="flex items-center gap-3">
                      <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                        <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                        </svg>
                      </div>
                      <div>
                        <p class="text-sm font-medium text-primary">{{ report.name }}</p>
                        <p class="text-xs text-text-muted">{{ report.category }}</p>
                      </div>
                    </div>
                  </td>
                  <td class="px-6 py-4 text-sm text-primary">{{ report.date }}</td>
                  <td class="px-6 py-4 text-sm text-primary">{{ report.size }}</td>
                  <td class="px-6 py-4">
                    <button class="px-4 py-2 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-lg transition-all flex items-center gap-2">
                      <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                      </svg>
                      Unduh
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div v-else class="bg-bg-card rounded-xl border border-border-light p-12 text-center">
          <div class="w-16 h-16 mx-auto mb-4 bg-gray-100 rounded-xl flex items-center justify-center">
            <svg class="w-8 h-8 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
          </div>
          <h3 class="text-lg font-semibold text-primary mb-2">Belum Ada Laporan</h3>
          <p class="text-sm text-text-secondary mb-6">Ekspor data dari Dasbor Analisis untuk menyimpan laporan pertama.</p>
          <router-link to="/" class="inline-flex items-center gap-2 px-6 py-2.5 bg-accent hover:bg-accent-hover text-white font-semibold rounded-lg transition-all">
            Mulai Analisis
            <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
            </svg>
          </router-link>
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
import AppHeader from '../components/layout/AppHeader.vue'

const searchQuery = ref('')

const reports = ref([
  { id: 1, name: 'Analisis Mouse Gaming - September', category: 'Aksesoris Komputer', date: '28 Sep 2024, 14:20', size: '2.4 MB' },
  { id: 2, name: 'Tren Keyboard Mechanical Q3', category: 'Periferal Input', date: '24 Sep 2024, 09:15', size: '4.1 MB' },
  { id: 3, name: 'Evaluasi Webcam & Headset Agustus', category: 'Aksesoris Video', date: '01 Sep 2024, 16:45', size: '5.8 MB' }
])

const totalStorage = computed(() => {
  const totalMB = reports.value.reduce((acc, r) => acc + parseFloat(r.size), 0)
  return totalMB.toFixed(1) + ' MB'
})

const storagePercentage = computed(() => {
  const totalMB = reports.value.reduce((acc, r) => acc + parseFloat(r.size), 0)
  return Math.min((totalMB / 1024) * 100, 100)
})
</script>
