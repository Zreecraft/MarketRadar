<template>
  <div class="min-h-screen flex flex-col bg-bg-main">
    <AppHeader />
    
    <main class="flex-1 w-full px-4 sm:px-6 lg:px-8 py-8 flex flex-col">
      <div class="max-w-7xl mx-auto w-full flex-1" :class="reports.length <= 5 ? 'flex flex-col justify-center' : ''">
      <!-- Header Section -->
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
        <div>
          <div class="inline-flex items-center gap-2 bg-accent-lighter px-3 py-1.5 rounded-full text-xs text-accent font-medium mb-4">
            <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            DOKUMENTASI & EKSPOR
          </div>
          <h1 class="text-3xl font-bold text-primary mb-2">Manajemen Laporan Pasar</h1>
          <p class="text-text-secondary">
            Kelola dan unduh riwayat berkas analisis pasar dalam format spreadsheet Excel.
          </p>
        </div>
        <button class="px-5 py-2.5 bg-accent hover:bg-accent-hover text-white font-semibold rounded-xl transition-all flex items-center gap-2 shadow-sm hover:shadow-md">
          <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
          </svg>
          Buat Laporan Baru
        </button>
      </div>

      <!-- Stats Cards -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
        <div class="bg-bg-card rounded-xl border border-border-light p-6">
          <div class="flex items-center justify-between mb-4">
            <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Total Laporan Tersedia</p>
            <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
            </div>
          </div>
          <p class="text-3xl font-bold text-primary mb-1">{{ reports.length }} File</p>
          <p class="text-xs text-text-muted flex items-center gap-1">
            <span class="w-1.5 h-1.5 bg-success rounded-full"></span>
            Arsip {{ reports.length > 0 ? 'aktif' : 'kosong' }}
          </p>
        </div>
        
        <div class="bg-bg-card rounded-xl border border-border-light p-6">
          <div class="flex items-center justify-between mb-4">
            <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Kapasitas Penyimpanan</p>
            <div class="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-blue-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4" />
              </svg>
            </div>
          </div>
          <p class="text-3xl font-bold text-primary mb-1">{{ totalStorage }}</p>
          <div class="mt-2">
            <div class="h-1.5 bg-gray-200 rounded-full overflow-hidden">
              <div class="h-full bg-accent rounded-full" :style="{ width: storagePercentage + '%' }"></div>
            </div>
          </div>
        </div>
        
        <div class="bg-bg-card rounded-xl border border-border-light p-6">
          <div class="flex items-center justify-between mb-4">
            <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Format Didukung</p>
            <div class="w-10 h-10 bg-green-50 rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
            </div>
          </div>
          <p class="text-3xl font-bold text-primary mb-1">Excel .XLSX</p>
          <p class="text-xs text-green-600 flex items-center gap-1">
            <svg class="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
            </svg>
            Kompatibel Microsoft Office & Google Sheets
          </p>
        </div>
      </div>

      <!-- Reports Table -->
      <div v-if="reports.length > 0" class="bg-bg-card rounded-xl border border-border-light overflow-hidden">
        <div class="p-6 border-b border-border-light">
          <div class="flex items-center justify-between">
            <div class="flex items-center gap-3">
              <h2 class="text-lg font-bold text-primary">Riwayat Laporan Pengguna</h2>
              <span class="px-2.5 py-0.5 bg-accent-lighter text-accent text-xs font-medium rounded-full">
                {{ reports.length }} Total
              </span>
            </div>
            <div class="relative">
              <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <svg class="w-4 h-4 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </div>
              <input
                v-model="searchQuery"
                type="text"
                placeholder="Cari laporan..."
                class="pl-9 pr-4 py-2 bg-[#F8F9FA] border border-border-color rounded-lg text-sm text-primary placeholder-text-muted focus:ring-2 focus:ring-accent outline-none w-64"
              />
            </div>
          </div>
        </div>
        
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead class="bg-[#F8F9FA]">
              <tr>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Nama Laporan</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Tanggal Dibuat</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Ukuran File</th>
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
                      <p class="text-xs text-text-muted">Kategori: {{ report.category }}</p>
                    </div>
                  </div>
                </td>
                <td class="px-6 py-4">
                  <p class="text-sm text-primary">{{ report.date }}</p>
                </td>
                <td class="px-6 py-4">
                  <p class="text-sm text-primary">{{ report.size }}</p>
                </td>
                <td class="px-6 py-4">
                  <button class="px-4 py-2 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-lg transition-all flex items-center gap-2">
                    <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                    </svg>
                    Unduh .XLSX
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else class="bg-bg-card rounded-xl border border-border-light overflow-hidden">
        <div class="p-12 text-center max-w-2xl mx-auto">
          <!-- Icon -->
          <div class="w-20 h-20 mx-auto mb-6 bg-gray-100 rounded-2xl flex items-center justify-center relative">
            <svg class="w-10 h-10 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <div class="absolute -bottom-1 -right-1 w-6 h-6 bg-success rounded-full flex items-center justify-center">
              <svg class="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
              </svg>
            </div>
          </div>
          
          <p class="text-xs text-text-muted mb-2">Riwayat Ekspor Kosong</p>
          <h2 class="text-2xl font-bold text-primary mb-3">Belum Ada Laporan yang Diunduh</h2>
          <p class="text-text-secondary mb-8 max-w-md mx-auto">
            Anda belum melakukan ekspor data ke format Excel. Silakan lakukan pencarian produk di Beranda atau masuk ke Dasbor Analisis, lalu klik tombol "Ekspor Excel" untuk menyimpan laporan pertama Anda.
          </p>
          
          <div class="flex flex-col sm:flex-row items-center justify-center gap-3">
            <router-link 
              to="/" 
              class="px-6 py-3 bg-accent hover:bg-accent-hover text-white font-semibold rounded-xl transition-all flex items-center gap-2 shadow-sm hover:shadow-md"
            >
              Mulai Analisis & Ekspor Data
              <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
              </svg>
            </router-link>
            <router-link 
              to="/dashboard" 
              class="px-6 py-3 bg-white border border-border-color text-primary font-semibold rounded-xl transition-all flex items-center gap-2 hover:bg-gray-50"
            >
              <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              Buka Dasbor Analisis
            </router-link>
          </div>
          
          <!-- Steps Guide -->
          <div class="mt-12 grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div class="p-4 bg-[#F8F9FA] rounded-xl">
              <div class="w-8 h-8 mx-auto mb-3 bg-accent-lighter rounded-lg flex items-center justify-center">
                <svg class="w-4 h-4 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </div>
              <p class="text-sm font-semibold text-primary mb-1">1. Temukan Tren</p>
              <p class="text-xs text-text-secondary">Cari kata kunci atau kategori komparasi di pasar.</p>
            </div>
            <div class="p-4 bg-[#F8F9FA] rounded-xl">
              <div class="w-8 h-8 mx-auto mb-3 bg-accent-lighter rounded-lg flex items-center justify-center">
                <svg class="w-4 h-4 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
                </svg>
              </div>
              <p class="text-sm font-semibold text-primary mb-1">2. Sesuaikan Filter</p>
              <p class="text-xs text-text-secondary">Atur rentang waktu, volume penjualan, dan metrik harga.</p>
            </div>
            <div class="p-4 bg-[#F8F9FA] rounded-xl">
              <div class="w-8 h-8 mx-auto mb-3 bg-accent-lighter rounded-lg flex items-center justify-center">
                <svg class="w-4 h-4 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                </svg>
              </div>
              <p class="text-sm font-semibold text-primary mb-1">3. Unduh .XLSX</p>
              <p class="text-xs text-text-secondary">Dapatkan spreadsheet terstruktur instan untuk tim Anda.</p>
            </div>
          </div>
        </div>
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
import AppHeader from '../components/layout/AppHeader.vue'

const searchQuery = ref('')

const reports = ref([
  {
    id: 1,
    name: 'Analisis Kemeja Pria - September',
    category: 'Pakaian Formal & Kasual',
    date: '28 Sep 2024, 14:20',
    size: '2.4 MB'
  },
  {
    id: 2,
    name: 'Tren Kosmetik Lokal Q3',
    category: 'Kecantikan & Perawatan',
    date: '24 Sep 2024, 09:15',
    size: '4.1 MB'
  },
  {
    id: 3,
    name: 'Evaluasi Gadget & Smartphone Agustus',
    category: 'Elektronik',
    date: '01 Sep 2024, 16:45',
    size: '5.8 MB'
  }
])

const totalStorage = computed(() => {
  const totalMB = reports.value.reduce((acc, report) => {
    const size = parseFloat(report.size)
    return acc + size
  }, 0)
  return totalMB.toFixed(1) + ' MB'
})

const storagePercentage = computed(() => {
  const totalMB = reports.value.reduce((acc, report) => {
    const size = parseFloat(report.size)
    return acc + size
  }, 0)
  return Math.min((totalMB / 1024) * 100, 100)
})
</script>
