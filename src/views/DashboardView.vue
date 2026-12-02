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
            <span v-if="searchStore.isMerged" class="px-2 py-0.5 bg-blue-100 text-blue-700 text-xs font-semibold rounded-full">GABUNGAN</span>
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
              <option value="7d">7 Hari Terakhir</option>
              <option value="14d">14 Hari Terakhir</option>
              <option value="30d">30 Hari Terakhir</option>
              <option value="all">Semua Data</option>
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
      <div v-if="!hasData" class="bg-bg-card rounded-xl border border-border-light p-12 md:p-16 text-center">
        <div class="w-20 h-20 mx-auto mb-6 rounded-2xl flex items-center justify-center"
          :class="(searchStore.scraperError || searchStore.error) ? 'bg-red-50' : 'bg-gray-100'">
          <svg v-if="searchStore.scraperError || searchStore.error" class="w-10 h-10 text-danger" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
          <svg v-else class="w-10 h-10 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
          </svg>
        </div>
        <h3 class="text-xl font-bold text-primary mb-2">
          {{ friendlyScraperError ? 'Data Belum Bisa Dimuat' : 'Data Belum Tersedia' }}
        </h3>
        <p class="text-text-secondary mb-6 max-w-lg mx-auto text-sm">
          {{ friendlyScraperError || 'Tidak ada data analisis untuk ditampilkan. Mulai pencarian produk dari halaman Beranda.' }}
        </p>
        <div class="flex flex-wrap items-center justify-center gap-3">
          <button
            v-if="currentKeyword && searchStore.currentSearch?.marketplace !== 'tokopedia'"
            @click="retryViaTokopedia"
            class="inline-flex items-center gap-2 px-6 py-3 bg-accent hover:bg-accent-hover text-white font-semibold rounded-xl transition-all shadow-sm hover:shadow-md"
          >
            Coba via Tokopedia
          </button>
          <router-link to="/" class="inline-flex items-center gap-2 px-6 py-3 bg-white border border-border-color hover:bg-gray-50 text-primary font-semibold rounded-xl transition-all">
            Mulai Analisis Baru
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
            </svg>
          </router-link>
        </div>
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
          <p class="text-3xl font-bold text-primary mb-1">{{ marketplaceCounts.total }}</p>
          <div class="flex items-center gap-2 mt-1">
            <span v-if="marketplaceCounts.tokopedia > 0" class="inline-flex items-center gap-1 text-xs">
              <span class="w-2 h-2 bg-teal-500 rounded-full"></span>
              <span class="text-teal-700 font-medium">{{ marketplaceCounts.tokopedia }} Tokopedia</span>
            </span>
            <span v-if="marketplaceCounts.tiktok > 0" class="inline-flex items-center gap-1 text-xs">
              <span class="w-2 h-2 bg-pink-500 rounded-full"></span>
              <span class="text-pink-700 font-medium">{{ marketplaceCounts.tiktok }} TikTok</span>
            </span>
            <span v-if="marketplaceCounts.shopee > 0" class="inline-flex items-center gap-1 text-xs">
              <span class="w-2 h-2 bg-orange-500 rounded-full"></span>
              <span class="text-orange-700 font-medium">{{ marketplaceCounts.shopee }} Shopee</span>
            </span>
          </div>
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
            <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">HARGA TERTINGGI</p>
            <div class="w-10 h-10 bg-green-50 rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
              </svg>
            </div>
          </div>
          <p class="text-3xl font-bold text-green-600 mb-1">Rp {{ maxPrice.toLocaleString('id-ID') }}</p>
          <p class="text-xs text-text-muted">Harga paling mahal</p>
        </div>
        <div class="bg-bg-card rounded-xl border border-border-light p-5">
          <div class="flex items-center justify-between mb-3">
            <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">RATA-RATA PENJUALAN</p>
            <div class="w-10 h-10 bg-amber-50 rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-amber-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
              </svg>
            </div>
          </div>
          <p class="text-3xl font-bold text-amber-600 mb-1">{{ avgSales.toLocaleString('id-ID') }} <span class="text-lg">terjual</span></p>
          <p class="text-xs text-text-muted">Rata-rata per produk</p>
        </div>
      </div>

      <div class="bg-bg-card rounded-xl border border-border-light p-6 mb-6">
        <div class="flex items-center justify-between mb-6">
          <div>
            <h2 class="text-lg font-bold text-primary">Estimasi Penjualan Harian</h2>
            <p class="text-sm text-text-secondary">{{ searchStore.isMerged ? 'Data gabungan dari multiple keyword' : 'Data dari ' + marketplaceLabel }}</p>
          </div>
          <div class="flex items-center gap-2 px-3 py-1.5 bg-accent-lighter rounded-full">
            <span class="w-2 h-2 bg-accent rounded-full animate-pulse"></span>
            <span v-if="searchStore.isMerged" class="text-xs text-blue-600 font-medium">Data Gabungan</span>
            <span v-else class="text-xs text-accent font-medium">Data Real</span>
            <span v-if="lastRefresh" class="text-xs text-text-muted ml-1">{{ lastRefresh }}</span>
          </div>
          <button
            v-if="!searchStore.isMerged && searchStore.currentSearch?.id"
            @click="handleSync"
            :disabled="searchStore.isSyncing"
            class="inline-flex items-center gap-2 px-4 py-2 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-sm hover:shadow-md"
          >
            <svg v-if="!searchStore.isSyncing" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
            <svg v-else class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            {{ searchStore.isSyncing ? 'Syncing...' : 'Sync Data' }}
          </button>
          <select
            v-if="!searchStore.isMerged && searchStore.currentSearch?.id"
            v-model="syncMarketplace"
            class="px-2 py-2 bg-[#F8F9FA] border border-border-color rounded-lg text-xs text-primary focus:ring-2 focus:ring-accent outline-none cursor-pointer"
          >
            <option value="">Tersimpan</option>
            <option value="tokopedia">Tokopedia</option>
            <option value="tiktok">TikTok Shop</option>
            <option value="all">Tokopedia & TikTok Shop</option>
            <option value="shopee" class="text-red-600 font-medium">🔴 Shopee (Tidak Bisa)</option>
          </select>
        </div>

        <div class="w-full h-64 sm:h-72 bg-gradient-to-b from-accent/5 to-transparent rounded-xl p-2">
          <canvas ref="chartCanvas"></canvas>
        </div>
      </div>

      <!-- Perbandingan Marketplace Charts -->
      <div v-if="marketplaceCounts.tokopedia > 0 && (marketplaceCounts.tiktok > 0 || marketplaceCounts.shopee > 0)" class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <!-- Chart Perbandingan Harga -->
        <div class="bg-bg-card rounded-xl border border-border-light p-6">
          <h3 class="text-sm font-bold text-primary mb-4">Perbandingan Harga Rata-rata</h3>
          <div class="w-full h-44 sm:h-48">
            <canvas ref="priceCompareCanvas"></canvas>
          </div>
        </div>
        <!-- Chart Perbandingan Volume -->
        <div class="bg-bg-card rounded-xl border border-border-light p-6">
          <h3 class="text-sm font-bold text-primary mb-4">Perbandingan Total Penjualan</h3>
          <div class="w-full h-44 sm:h-48">
            <canvas ref="volumeCompareCanvas"></canvas>
          </div>
        </div>
      </div>

      <div class="bg-bg-card rounded-xl border border-border-light overflow-hidden">
        <div class="p-6 border-b border-border-light">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 class="text-lg font-bold text-primary">Direktori Produk Unggulan</h2>
              <p class="text-sm text-text-secondary">Produk dengan performa dan likuiditas tertinggi.</p>
            </div>
            <div class="flex flex-wrap items-center gap-2">
              <div class="flex bg-[#F8F9FA] border border-border-color rounded-lg overflow-hidden">
                <button
                  @click="selectedMarketplace = 'all'"
                  :class="selectedMarketplace === 'all' ? 'bg-gray-800 text-white' : 'bg-transparent text-text-secondary hover:bg-gray-200'"
                  class="min-h-10 px-3 py-1.5 text-xs font-medium transition-all"
                >
                  Semua ({{ marketplaceCounts.total }})
                </button>
                <button
                  @click="selectedMarketplace = 'tokopedia'"
                  :class="selectedMarketplace === 'tokopedia' ? 'bg-teal-600 text-white' : 'bg-transparent text-teal-700 hover:bg-teal-50'"
                  class="min-h-10 px-3 py-1.5 text-xs font-medium transition-all border-l border-border-color"
                >
                  Tokopedia ({{ marketplaceCounts.tokopedia }})
                </button>
                <button
                  v-if="marketplaceCounts.tiktok > 0"
                  @click="selectedMarketplace = 'tiktok'"
                  :class="selectedMarketplace === 'tiktok' ? 'bg-pink-600 text-white' : 'bg-transparent text-pink-700 hover:bg-pink-50'"
                  class="min-h-10 px-3 py-1.5 text-xs font-medium transition-all border-l border-border-color"
                >
                  TikTok ({{ marketplaceCounts.tiktok }})
                </button>
                <button
                  v-if="marketplaceCounts.shopee > 0"
                  @click="selectedMarketplace = 'shopee'"
                  :class="selectedMarketplace === 'shopee' ? 'bg-orange-600 text-white' : 'bg-transparent text-orange-700 hover:bg-orange-50'"
                  class="min-h-10 px-3 py-1.5 text-xs font-medium transition-all border-l border-border-color"
                >
                  Shopee ({{ marketplaceCounts.shopee }})
                </button>
              </div>
              <select
                v-model="selectedSegment"
                class="min-h-10 px-3 py-1.5 bg-[#F8F9FA] border border-border-color rounded-lg text-xs text-primary focus:ring-2 focus:ring-accent outline-none cursor-pointer"
              >
                <option value="all">Semua Segmen</option>
                <option value="premium">Premium (&gt; 500rb)</option>
                <option value="mid-range">Mid-Range (150-500rb)</option>
                <option value="budget">Budget (&lt; 150rb)</option>
              </select>
            </div>
          </div>
        </div>

        <!-- Banner jujur: data lama / kuota habis (produk tetap tampil) -->
        <div
          v-if="products.length > 0 && searchStore.scraperError"
          class="mx-4 md:mx-6 mt-4 flex items-start gap-3 rounded-lg border border-amber-300 bg-amber-50 px-4 py-3"
          role="alert"
        >
          <svg class="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
          <div class="text-sm">
            <p class="font-semibold text-amber-800">
              {{ searchStore.scraperError.includes('jam lalu') ? 'Menampilkan Data Tersimpan' : 'Informasi Sumber Data' }}
            </p>
            <p class="text-amber-700 mt-0.5">{{ friendlyScraperError }}</p>
          </div>
        </div>

        <div class="overflow-x-auto">
          <table v-if="products.length > 0" class="hidden md:table w-full">
            <thead class="bg-[#F8F9FA]">
              <tr>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Foto</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Nama Produk</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Sumber</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Harga</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Terjual</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Rating</th>
                <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Aksi</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-border-light">
              <tr v-for="product in paginatedProducts" :key="product.id" class="hover:bg-[#F8F9FA] transition-colors">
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
                <td class="px-6 py-4">
                  <span v-if="product.marketplace === 'shopee'" class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-orange-50 text-orange-700 border border-orange-200">Shopee</span>
                  <span v-else-if="product.marketplace === 'tiktok'" class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-pink-50 text-pink-700 border border-pink-200">TikTok Shop</span>
                  <span v-else-if="product.marketplace === 'tokopedia'" class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-teal-50 text-teal-700 border border-teal-200">Tokopedia</span>
                  <span v-else class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-gray-50 text-gray-700 border border-gray-200">{{ product.marketplace || 'Unknown' }}</span>
                </td>
                <td class="px-6 py-4"><p class="text-sm font-semibold text-primary">{{ product.price }}</p></td>
                <td class="px-6 py-4"><p class="text-sm text-primary">{{ product.sold }}</p></td>
                <td class="px-6 py-4">
                  <div class="flex items-center gap-1">
                    <svg class="w-4 h-4 text-amber-400 fill-current" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" /></svg>
                    <span class="text-sm text-primary font-medium">{{ product.rating_raw }}</span>
                    <span class="text-xs text-text-muted">({{ product.review_count || 0 }} ulasan)</span>
                  </div>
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

          <!-- Mobile: kartu produk (HP) - tanpa scroll horizontal -->
          <div v-if="products.length > 0" class="md:hidden divide-y divide-border-light">
            <div v-for="product in paginatedProducts" :key="'m-' + product.id" class="p-4 flex gap-3">
              <div class="w-16 h-16 bg-gray-100 rounded-lg overflow-hidden flex-shrink-0">
                <img
                  :src="product.image_url"
                  :alt="product.title || product.name"
                  referrerpolicy="no-referrer"
                  class="w-full h-full object-cover"
                  @error="(e) => { e.target.onerror = null; e.target.src = 'https://images.unsplash.com/photo-1609592807967-0af6d77e48b1?w=200&q=80'; }"
                />
              </div>
              <div class="flex-1 min-w-0">
                <p class="text-sm font-medium text-primary line-clamp-2">{{ product.title || product.name }}</p>
                <p class="text-xs text-text-muted mt-0.5 truncate">{{ product.shop_name }}</p>
                <div class="flex flex-wrap items-center gap-x-3 gap-y-1 mt-2">
                  <span class="text-sm font-bold text-accent">{{ product.price }}</span>
                  <span class="text-xs text-text-secondary">{{ product.sold }}</span>
                  <span class="inline-flex items-center gap-1 text-xs text-text-secondary">
                    <svg class="w-3.5 h-3.5 text-amber-400 fill-current" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" /></svg>
                    {{ product.rating_raw }} ({{ product.review_count || 0 }} ulasan)
                  </span>
                  <span v-if="product.marketplace === 'shopee'" class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-orange-50 text-orange-700 border border-orange-200">Shopee</span>
                  <span v-else-if="product.marketplace === 'tiktok'" class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-pink-50 text-pink-700 border border-pink-200">TikTok Shop</span>
                  <span v-else-if="product.marketplace === 'tokopedia'" class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-teal-50 text-teal-700 border border-teal-200">Tokopedia</span>
                </div>
                <router-link
                  :to="'/products/' + product.id"
                  class="mt-2.5 flex items-center justify-center gap-1.5 w-full min-h-10 px-4 py-2.5 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-lg transition-all"
                >
                  Lihat Detail
                  <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
                  </svg>
                </router-link>
              </div>
            </div>
          </div>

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
          <p class="text-sm text-text-secondary">Menampilkan {{ Math.min(productPage * 10 + 1, products.length) }}-{{ Math.min((productPage + 1) * 10, products.length) }} dari {{ products.length }} produk{{ selectedSegment !== 'all' ? ' (filtered)' : '' }}</p>
          <div v-if="totalProductPages > 1" class="flex items-center gap-2">
            <button @click="productPage--" :disabled="productPage === 0" class="min-h-10 px-3 py-1.5 text-sm text-text-secondary hover:bg-gray-100 rounded-lg transition-colors disabled:opacity-40 disabled:cursor-not-allowed">Sebelumnya</button>
            <button v-for="p in totalProductPages" :key="p" @click="productPage = p - 1" class="min-h-10 px-3 py-1.5 text-sm rounded-lg transition-colors" :class="productPage === p - 1 ? 'bg-accent text-white' : 'text-text-secondary hover:bg-gray-100'">{{ p }}</button>
            <button @click="productPage++" :disabled="productPage >= totalProductPages - 1" class="min-h-10 px-3 py-1.5 text-sm text-text-secondary hover:bg-gray-100 rounded-lg transition-colors disabled:opacity-40 disabled:cursor-not-allowed">Selanjutnya</button>
          </div>
        </div>
      </div>
      </template>
    </main>

    <footer class="pt-6 pb-[calc(1.5rem+env(safe-area-inset-bottom,0px))] text-center text-xs text-text-muted border-t border-border-light bg-bg-card">
      <p>&copy; 2024 MarketRadar. All rights reserved.</p>
    </footer>

    <ToastNotification
      :show="toastShow"
      :message="toastMessage"
      :type="toastType"
      @dismiss="toastShow = false"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { Chart, registerables } from 'chart.js'
import AppHeader from '../components/layout/AppHeader.vue'
import ToastNotification from '../components/ToastNotification.vue'
import { useSearchStore, formatFriendlyError } from '../stores/search'
import { proxyImageUrl } from '../services/api'

Chart.register(...registerables)

const router = useRouter()
const searchStore = useSearchStore()
const chartCanvas = ref(null)
const priceCompareCanvas = ref(null)
const volumeCompareCanvas = ref(null)
let chartInstance = null
let refreshInterval = null

const currentKeyword = computed(() => searchStore.currentSearch?.keyword || '')
const selectedTimeFilter = ref('24h')
// '' = "Tersimpan": sync memakai marketplace riwayat, BUKAN default 'all'
// (dulu default 'all' bikin riwayat tokopedia ikut ke-flip & produk tercampur)
const syncMarketplace = ref('')
const selectedSegment = ref('all')
const selectedMarketplace = ref('all')
const productSearch = ref('')
const lastRefresh = ref('')
const productPage = ref(0)
const PRODUCTS_PER_PAGE = 10
const totalProductPages = computed(() => Math.ceil(products.value.length / PRODUCTS_PER_PAGE))
const paginatedProducts = computed(() => {
  const start = productPage.value * PRODUCTS_PER_PAGE
  return products.value.slice(start, start + PRODUCTS_PER_PAGE)
})

const filterBySegment = (items) => {
  let filtered = items
  if (selectedMarketplace.value !== 'all') {
    filtered = filtered.filter(p => p.marketplace === selectedMarketplace.value)
  }
  if (selectedSegment.value !== 'all') {
    filtered = filtered.filter(p => {
      const price = typeof p.price === 'number' ? p.price : parseInt(String(p.price).replace(/[^\d]/g, '')) || 0
      if (selectedSegment.value === 'budget') return price < 150000
      if (selectedSegment.value === 'mid-range') return price >= 150000 && price <= 500000
      if (selectedSegment.value === 'premium') return price > 500000
      return true
    })
  }
  return filtered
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

const marketplaceCounts = computed(() => {
  const products = searchStore.currentProducts || []
  return {
    total: products.length,
    tokopedia: products.filter(p => p.marketplace === 'tokopedia').length,
    tiktok: products.filter(p => p.marketplace === 'tiktok').length,
    shopee: products.filter(p => p.marketplace === 'shopee').length,
  }
})

const marketplaceLabel = computed(() => {
  if (searchStore.isMerged) return 'Data Gabungan'
  const mp = searchStore.currentSearch?.marketplace
  if (mp === 'all') return 'Tokopedia & TikTok Shop'
  if (mp === 'tiktok') return 'TikTok Shop'
  if (mp === 'shopee') return 'Shopee'
  return 'Tokopedia'
})

const hasData = computed(() => searchStore.currentProducts.length > 0)
const friendlyScraperError = computed(() => formatFriendlyError(searchStore.scraperError || searchStore.error))
const hasChartData = computed(() => searchStore.currentChartData.length > 0)
const noProducts = computed(() => searchStore.currentProducts.length === 0 && searchStore.currentMetrics !== null)

const toastShow = ref(false)
const toastMessage = ref('')
const toastType = ref('success')
const showToast = (msg, type = 'success') => {
  toastMessage.value = msg
  toastType.value = type
  toastShow.value = true
}

const retryViaTokopedia = () => {
  if (!currentKeyword.value) return
  searchStore.setCurrentSearch({
    ...(searchStore.currentSearch || {}),
    keyword: currentKeyword.value,
    marketplace: 'tokopedia',
  })
  router.push('/loading')
}

const maxPrice = computed(() => {
  const prices = searchStore.currentProducts.map(p => p.price || 0).filter(p => p > 0)
  return prices.length > 0 ? Math.max(...prices) : 0
})

const minPrice = computed(() => {
  const prices = searchStore.currentProducts.map(p => p.price || 0).filter(p => p > 0)
  return prices.length > 0 ? Math.min(...prices) : 0
})

const avgSales = computed(() => {
  const volume = parseInt(metrics.value.market_volume) || 0
  const total = metrics.value.total_products || 0
  return total > 0 ? Math.round(volume / total) : 0
})

const filteredChartData = computed(() => {
  const data = searchStore.currentChartData
  if (!data || data.length === 0) return []
  const filter = selectedTimeFilter.value
  let filtered = [...data]

  if (filter === '7d') {
    filtered = data.slice(-7)
  } else if (filter === '14d') {
    filtered = data.slice(-14)
  } else if (filter === '30d') {
    filtered = data.slice(-30)
  }

  if (selectedSegment.value !== 'all' && searchStore.currentProducts.length > 0) {
    const total = searchStore.currentProducts.length
    const segFiltered = filterBySegment(searchStore.currentProducts).length
    const ratio = segFiltered / total
    filtered = filtered.map(d => ({
      ...d,
      estimated_sales: Math.round((d.estimated_sales || 0) * ratio),
      reviews_delta: Math.round((d.reviews_delta || 0) * ratio),
      transactions: Math.round((d.transactions || 0) * ratio),
    }))
  }
  return filtered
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
    const res = await searchStore.syncSearch(searchStore.currentSearch.id, syncMarketplace.value)
    updateLastRefresh()
    if (res?.scraper_error) {
      showToast(formatFriendlyError(res.scraper_error), 'error')
    } else {
      showToast('Data berhasil disinkronkan!', 'success')
    }
  } catch (e) {
    const msg = e.response?.data?.detail || 'Gagal sync data. Coba lagi nanti.'
    showToast(msg, 'error')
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
  const hasMarketplace = chartData.some(d => d.marketplace)

  let datasets = []

  if (hasMarketplace) {
    const labels = [...new Set(chartData.map(d => d.date || d.hour || ''))]
    const seriesConfigs = [
      { key: 'tokopedia', label: 'Tokopedia', color: '#0D9488', bg: 'rgba(13, 148, 136, 0.1)' },
      { key: 'tiktok', label: 'TikTok Shop', color: '#EC4899', bg: 'rgba(236, 72, 153, 0.1)' },
      { key: 'shopee', label: 'Shopee', color: '#EE4D2D', bg: 'rgba(238, 77, 45, 0.1)' },
    ]

    datasets = []
    for (const cfg of seriesConfigs) {
      const rows = chartData.filter(d => d.marketplace === cfg.key)
      if (rows.length === 0) continue
      datasets.push(
        {
          label: `Penjualan - ${cfg.label}`,
          data: labels.map(l => {
            const match = rows.find(d => (d.date || d.hour) === l)
            return match ? (match.estimated_sales || match.transactions || 0) : 0
          }),
          borderColor: cfg.color,
          backgroundColor: cfg.bg,
          borderWidth: 2.5,
          fill: true,
          tension: 0.4,
          pointRadius: 3,
          pointBackgroundColor: '#ffffff',
          pointBorderColor: cfg.color,
          pointBorderWidth: 2,
          pointHoverRadius: 6,
        },
        {
          label: `Review - ${cfg.label}`,
          data: labels.map(l => {
            const match = rows.find(d => (d.date || d.hour) === l)
            return match ? (match.reviews_delta || 0) : 0
          }),
          borderColor: cfg.color,
          borderWidth: 2,
          fill: false,
          tension: 0.4,
          pointRadius: 2,
          pointBackgroundColor: '#ffffff',
          pointBorderColor: cfg.color,
          borderDash: [5, 5],
          yAxisID: 'y1',
        }
      )
    }

    chartInstance = new Chart(ctx, {
      type: 'line',
      data: { labels, datasets },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { intersect: false, mode: 'index' },
        plugins: {
          legend: {
            display: true,
            position: 'top',
            labels: { usePointStyle: true, padding: 12, font: { size: 10 } }
          },
          tooltip: {
            backgroundColor: '#0F172A',
            titleColor: '#F8FAFC',
            bodyColor: '#F8FAFC',
            padding: 12,
            cornerRadius: 8,
            callbacks: {
              title: (items) => items[0].label,
              label: (item) => `${item.dataset.label}: ${item.raw.toLocaleString('id-ID')}`,
            }
          }
        },
        scales: {
          x: { grid: { display: false }, ticks: { color: '#94A3B8', font: { size: 11 }, maxTicksLimit: 10 }, border: { display: false } },
          y: { position: 'left', grid: { color: '#E2E8F0', drawBorder: false }, ticks: { color: '#94A3B8', font: { size: 11 }, callback: (val) => val >= 1000 ? (val / 1000) + 'K' : val }, border: { display: false }, title: { display: true, text: 'Estimasi Penjualan', color: '#94A3B8', font: { size: 11 } } },
          y1: { position: 'right', grid: { display: false }, ticks: { color: '#F59E0B', font: { size: 11 } }, border: { display: false }, title: { display: true, text: 'Review Baru', color: '#F59E0B', font: { size: 11 } } }
        }
      }
    })
    return
  }

  chartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels: chartData.map(d => d.date || d.hour || ''),
      datasets: [{
        label: 'Estimasi Penjualan',
        data: chartData.map(d => d.estimated_sales || d.transactions || 0),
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
      }, {
        label: 'Review Baru',
        data: chartData.map(d => d.reviews_delta || 0),
        borderColor: '#F59E0B',
        backgroundColor: 'rgba(245, 158, 11, 0.1)',
        borderWidth: 2,
        fill: false,
        tension: 0.4,
        pointRadius: 2,
        pointBackgroundColor: '#ffffff',
        pointBorderColor: '#F59E0B',
        pointBorderWidth: 2,
        borderDash: [5, 5],
        yAxisID: 'y1',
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
        legend: {
          display: true,
          position: 'top',
          labels: { usePointStyle: true, padding: 15, font: { size: 11 } }
        },
        tooltip: {
          backgroundColor: '#0F172A',
          titleColor: '#F8FAFC',
          bodyColor: '#F8FAFC',
          padding: 12,
          cornerRadius: 8,
          callbacks: {
            title: (items) => items[0].label,
            label: (item) => {
              if (item.datasetIndex === 0) return `Estimasi: ${item.raw.toLocaleString('id-ID')} penjualan`
              return `Review Baru: ${item.raw.toLocaleString('id-ID')}`
            },
          }
        }
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: {
            color: '#94A3B8',
            font: { size: 11 },
            maxTicksLimit: 10,
          },
          border: { display: false },
        },
        y: {
          position: 'left',
          grid: { color: '#E2E8F0', drawBorder: false },
          ticks: {
            color: '#94A3B8',
            font: { size: 11 },
            callback: (val) => val >= 1000 ? (val / 1000) + 'K' : val,
          },
          border: { display: false },
          title: { display: true, text: 'Estimasi Penjualan', color: '#94A3B8', font: { size: 11 } },
        },
        y1: {
          position: 'right',
          grid: { display: false },
          ticks: {
            color: '#F59E0B',
            font: { size: 11 },
          },
          border: { display: false },
          title: { display: true, text: 'Review Baru', color: '#F59E0B', font: { size: 11 } },
        }
      }
    }
  })
  updateLastRefresh()
}

let priceChartInstance = null
let volumeChartInstance = null

const renderComparisonCharts = async () => {
  await nextTick()
  if (!priceCompareCanvas.value || !volumeCompareCanvas.value) return

  const allProducts = searchStore.currentProducts || []
  if (allProducts.length === 0) return

  const topoProducts = allProducts.filter(p => p.marketplace === 'tokopedia')
  const shopeeProducts = allProducts.filter(p => p.marketplace === 'shopee')

  if (topoProducts.length === 0 || shopeeProducts.length === 0) return

  const topoAvgPrice = Math.round(topoProducts.reduce((s, p) => s + (p.price || 0), 0) / topoProducts.length)
  const shopeeAvgPrice = Math.round(shopeeProducts.reduce((s, p) => s + (p.price || 0), 0) / shopeeProducts.length)
  const topoTotalSold = topoProducts.reduce((s, p) => s + (p.sold_count || 0), 0)
  const shopeeTotalSold = shopeeProducts.reduce((s, p) => s + (p.sold_count || 0), 0)

  if (priceChartInstance) priceChartInstance.destroy()
  if (volumeChartInstance) volumeChartInstance.destroy()

  priceChartInstance = new Chart(priceCompareCanvas.value.getContext('2d'), {
    type: 'bar',
    data: {
      labels: ['Rata-rata Harga'],
      datasets: [
        { label: 'Tokopedia', data: [topoAvgPrice], backgroundColor: 'rgba(13, 148, 136, 0.8)', borderColor: '#0D9488', borderWidth: 2, borderRadius: 6 },
        { label: 'Shopee', data: [shopeeAvgPrice], backgroundColor: 'rgba(238, 77, 45, 0.8)', borderColor: '#EE4D2D', borderWidth: 2, borderRadius: 6 },
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: true, position: 'top', labels: { usePointStyle: true, padding: 10, font: { size: 11 } } } },
      scales: { y: { beginAtZero: true, ticks: { callback: (v) => 'Rp ' + v.toLocaleString('id-ID') } } }
    }
  })

  volumeChartInstance = new Chart(volumeCompareCanvas.value.getContext('2d'), {
    type: 'bar',
    data: {
      labels: ['Total Terjual'],
      datasets: [
        { label: 'Tokopedia', data: [topoTotalSold], backgroundColor: 'rgba(13, 148, 136, 0.8)', borderColor: '#0D9488', borderWidth: 2, borderRadius: 6 },
        { label: 'Shopee', data: [shopeeTotalSold], backgroundColor: 'rgba(238, 77, 45, 0.8)', borderColor: '#EE4D2D', borderWidth: 2, borderRadius: 6 },
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: true, position: 'top', labels: { usePointStyle: true, padding: 10, font: { size: 11 } } } },
      scales: { y: { beginAtZero: true, ticks: { callback: (v) => v.toLocaleString('id-ID') } } }
    }
  })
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
  if (!hasData.value && !searchStore.scraperError && !searchStore.error) {
    await searchStore.fetchHistory()
    if (searchStore.searchHistory.length > 0) {
      await searchStore.openSearch(searchStore.searchHistory[0].id)
    }
  }
  if (hasChartData.value) {
    renderChart()
    renderComparisonCharts()
  }
  startAutoRefresh()
  watch(() => searchStore.currentChartData, () => {
    if (hasChartData.value) renderChart()
    renderComparisonCharts()
  }, { deep: true })
  watch(() => searchStore.currentProducts, () => {
    renderComparisonCharts()
  }, { deep: true })
  watch(selectedTimeFilter, () => {
    if (hasChartData.value) renderChart()
  })
  watch(selectedSegment, () => {
    productPage.value = 0
    if (hasChartData.value) renderChart()
  })
})

onUnmounted(() => {
  stopAutoRefresh()
  searchStore.clearMerge()
  if (chartInstance) { chartInstance.destroy(); chartInstance = null }
  if (priceChartInstance) { priceChartInstance.destroy(); priceChartInstance = null }
  if (volumeChartInstance) { volumeChartInstance.destroy(); volumeChartInstance = null }
})
</script>
