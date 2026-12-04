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

      <div v-if="isLoading" class="flex flex-col items-center justify-center py-20">
        <svg class="animate-spin w-10 h-10 text-accent mb-4" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
        <p class="text-text-secondary">Memuat data produk...</p>
      </div>

      <div v-else-if="error" class="bg-bg-card rounded-2xl border border-border-light p-12 text-center">
        <div class="w-16 h-16 mx-auto mb-4 bg-red-50 rounded-full flex items-center justify-center">
          <svg class="w-8 h-8 text-danger" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
        </div>
        <h3 class="text-lg font-semibold text-primary mb-2">Gagal Memuat Data</h3>
        <p class="text-sm text-text-secondary">{{ error }}</p>
      </div>

      <template v-else-if="product">
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
        <div class="bg-bg-card rounded-2xl border border-border-light p-6">
          <div class="aspect-square bg-gradient-to-br from-gray-100 to-gray-200 rounded-xl flex items-center justify-center overflow-hidden">
            <img
              :src="proxyImageUrl(product.image_url)"
              :alt="product.name"
              referrerpolicy="no-referrer"
              class="w-full h-full object-cover"
              @error="(e) => { e.target.src = 'https://images.unsplash.com/photo-1609592807967-0af6d77e48b1?w=800&q=80'; }"
            />
          </div>
        </div>

        <div class="bg-bg-card rounded-2xl border border-border-light p-8">
          <div class="flex items-center gap-3 mb-4">
            <h1 class="text-3xl font-bold text-primary">{{ product.name }}</h1>
            <span v-if="product.marketplace === 'shopee'" class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold bg-orange-50 text-orange-700 border border-orange-200">Shopee</span>
            <span v-else-if="product.marketplace === 'tiktok'" class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold bg-pink-50 text-pink-700 border border-pink-200">TikTok Shop</span>
            <span v-else class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold bg-teal-50 text-teal-700 border border-teal-200">Tokopedia</span>
          </div>
          <div class="flex items-end gap-3 mb-6">
            <span class="text-4xl font-bold text-accent">Rp {{ (product.price || 0).toLocaleString('id-ID') }}</span>
          </div>
          <div class="grid grid-cols-2 gap-6 mb-8 pb-8 border-b border-border-light">
            <div>
              <p class="text-sm text-text-secondary mb-1">Total Terjual</p>
              <p class="text-2xl font-bold text-primary">{{ (product.sold_count || 0).toLocaleString('id-ID') }} unit</p>
            </div>
            <div>
              <p class="text-sm text-text-secondary mb-1">Rating</p>
              <div class="flex items-center gap-2">
                <svg class="w-5 h-5 text-amber-400 fill-current" viewBox="0 0 20 20">
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
                <span class="text-2xl font-bold text-primary">{{ product.rating }}</span>
                <span class="text-sm text-text-muted">({{ product.review_count }} ulasan)</span>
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

      <div class="bg-bg-card rounded-2xl border border-border-light p-6 mb-8">
        <div class="flex items-center justify-between mb-6">
          <div>
            <h2 class="text-lg font-bold text-primary">Estimasi Penjualan Harian</h2>
            <p class="text-sm text-text-secondary">Pertumbuhan ulasan produk dari waktu ke waktu.</p>
          </div>
          <div class="flex items-center gap-2 px-3 py-1.5 bg-accent-lighter rounded-full">
            <span class="w-2 h-2 bg-accent rounded-full animate-pulse"></span>
            <span class="text-xs text-accent font-medium">Data Real</span>
          </div>
        </div>
        <div class="w-full h-64 sm:h-72 bg-gradient-to-b from-accent/5 to-transparent rounded-xl p-2">
          <canvas v-if="hasChartData" ref="chartCanvas"></canvas>
          <div v-else class="h-full flex flex-col items-center justify-center text-center">
            <svg class="w-12 h-12 text-text-muted mb-3" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" /></svg>
            <p class="text-sm font-medium text-text-secondary">Grafik belum tersedia</p>
            <p class="text-xs text-text-muted mt-1">Total terjual: {{ product.sold_count?.toLocaleString('id-ID') || 0 }} unit | Rating: {{ product.rating }} ({{ product.review_count }} ulasan)</p>
          </div>
        </div>
      </div>

      <div class="bg-bg-card rounded-2xl border border-border-light p-6 mb-8" v-if="product.description">
        <h2 class="text-lg font-bold text-primary mb-3">Deskripsi Produk</h2>
        <p class="text-sm text-text-secondary leading-relaxed whitespace-pre-line">{{ product.description }}</p>
      </div>

      <!-- Competitors with Pagination -->
      <div class="bg-bg-card rounded-2xl border border-border-light overflow-hidden mb-8" v-if="allCompetitors.length > 0">
        <div class="p-6 border-b border-border-light">
          <h2 class="text-lg font-bold text-primary">Perbandingan Pesaing</h2>
          <p class="text-sm text-text-secondary">Harga, rating, dan performa kompetitor terdekat.</p>
        </div>
        <div class="overflow-x-auto">
          <table class="hidden md:table w-full">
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
              <tr v-for="c in paginatedCompetitors" :key="c.id" class="hover:bg-[#F8F9FA] transition-colors">
                <td class="px-6 py-4">
                  <div class="flex items-center gap-3">
                    <div class="w-10 h-10 bg-gray-100 rounded-lg flex items-center justify-center overflow-hidden flex-shrink-0">
                      <img v-if="c.image_url" :src="proxyImageUrl(c.image_url)" :alt="c.name" referrerpolicy="no-referrer" class="w-full h-full object-cover" @error="(e) => e.target.style.display='none'" />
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
                    <span class="text-xs text-text-muted">({{ c.review_count || 0 }} ulasan)</span>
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

        <!-- Mobile: kartu pesaing (HP) - tanpa scroll horizontal -->
        <div class="md:hidden divide-y divide-border-light">
          <div v-for="c in paginatedCompetitors" :key="'m-' + c.id" class="p-4">
            <div class="flex items-center gap-3">
              <div class="w-10 h-10 bg-gray-100 rounded-lg overflow-hidden flex-shrink-0">
                <img v-if="c.image_url" :src="proxyImageUrl(c.image_url)" :alt="c.name" referrerpolicy="no-referrer" class="w-full h-full object-cover" @error="(e) => e.target.style.display='none'" />
              </div>
              <div class="flex-1 min-w-0">
                <p class="text-sm font-medium text-primary truncate" :title="c.name">{{ c.name }}</p>
                <p class="text-xs text-text-muted truncate">{{ c.shop_name }}</p>
              </div>
              <span class="text-sm font-bold text-accent whitespace-nowrap">Rp {{ c.price.toLocaleString('id-ID') }}</span>
            </div>
            <div class="flex flex-wrap items-center justify-between gap-2 mt-3">
              <div class="flex items-center gap-1 text-xs text-text-secondary">
                <svg class="w-3.5 h-3.5 text-amber-400 fill-current" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" /></svg>
                <span class="mr-2">{{ c.rating }} ({{ c.review_count || 0 }} ulasan)</span>
                <span>Terjual {{ c.sold_count.toLocaleString('id-ID') }}</span>
              </div>
              <router-link
                :to="'/products/' + c.id"
                class="inline-flex items-center min-h-10 px-4 py-1.5 text-sm font-semibold text-accent bg-accent-lighter hover:bg-accent/20 rounded-lg transition-colors"
              >
                Lihat Detail
              </router-link>
            </div>
          </div>
        </div>

        <div v-if="totalCompetitorPages > 1" class="px-6 py-4 border-t border-border-light flex items-center justify-between">
          <p class="text-sm text-text-secondary">Pesaing {{ competitorPage * 10 + 1 }}-{{ Math.min((competitorPage + 1) * 10, allCompetitors.length) }} dari {{ allCompetitors.length }}</p>
          <div class="flex items-center gap-2">
            <button @click="competitorPage--" :disabled="competitorPage === 0" class="min-h-10 px-3 py-1.5 text-sm text-text-secondary hover:bg-gray-100 rounded-lg transition-colors disabled:opacity-40 disabled:cursor-not-allowed">Sebelumnya</button>
            <button v-for="p in totalCompetitorPages" :key="p" @click="competitorPage = p - 1" class="min-h-10 px-3 py-1.5 text-sm rounded-lg transition-colors" :class="competitorPage === p - 1 ? 'bg-accent text-white' : 'text-text-secondary hover:bg-gray-100'">{{ p }}</button>
            <button @click="competitorPage++" :disabled="competitorPage >= totalCompetitorPages - 1" class="min-h-10 px-3 py-1.5 text-sm text-text-secondary hover:bg-gray-100 rounded-lg transition-colors disabled:opacity-40 disabled:cursor-not-allowed">Selanjutnya</button>
          </div>
        </div>
      </div>

      <!-- Ulasan Produk - On Demand -->
      <div class="bg-bg-card rounded-2xl border border-border-light overflow-hidden mb-8">
        <div class="p-6 border-b border-border-light">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-lg font-bold text-primary">Ulasan Produk</h2>
              <p class="text-sm text-text-secondary">{{ reviewsLoading ? 'Memuat ulasan...' : `${productReviews.length} ulasan dari pembeli` }}</p>
            </div>
            <button
              v-if="productReviews.length === 0 && !reviewsLoading"
              @click="fetchReviews"
              class="inline-flex items-center gap-2 px-4 py-2 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-lg transition-all shadow-sm hover:shadow-md"
            >
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" /></svg>
              Muat Ulasan
            </button>
            <div v-else-if="reviewsLoading" class="flex items-center gap-2 text-sm text-accent">
              <svg class="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path></svg>
              Mengambil dari {{ product?.marketplace === 'tiktok' ? 'TikTok Shop' : (product?.marketplace === 'shopee' ? 'Shopee' : 'Tokopedia') }}...
            </div>
            <span v-else class="text-xs px-2 py-1 bg-accent-lighter text-accent rounded-full font-medium">Live Data</span>
          </div>
        </div>

        <!-- Review Summary -->
        <div v-if="reviewSummary" class="px-6 py-4 border-b border-border-light bg-[#FAFBFC]">
          <div class="flex items-center gap-8">
            <div class="text-center">
              <p class="text-3xl font-bold text-primary">{{ reviewSummary.average_rating }}</p>
              <div class="flex items-center gap-0.5 mt-1">
                <svg v-for="i in 5" :key="i" class="w-4 h-4" :class="i <= Math.round(reviewSummary.average_rating) ? 'text-amber-400' : 'text-gray-200'" fill="currentColor" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" /></svg>
              </div>
            </div>
            <div class="flex-1 space-y-1">
              <div v-for="star in [5,4,3,2,1]" :key="star" class="flex items-center gap-2">
                <span class="text-xs text-text-muted w-3">{{ star }}</span>
                <svg class="w-3 h-3 text-amber-400" fill="currentColor" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" /></svg>
                <div class="flex-1 h-2 bg-gray-100 rounded-full overflow-hidden">
                  <div class="h-full bg-amber-400 rounded-full" :style="{ width: ((reviewSummary.rating_breakdown[star] / Math.max(reviewSummary.total_reviews, 1)) * 100) + '%' }"></div>
                </div>
                <span class="text-xs text-text-muted w-6 text-right">{{ reviewSummary.rating_breakdown[star] }}</span>
              </div>
            </div>
          </div>
          <div v-if="reviewSummary.top_variants && reviewSummary.top_variants.length > 0" class="mt-3 flex flex-wrap gap-1.5">
            <span v-for="v in reviewSummary.top_variants" :key="v" class="px-2 py-0.5 bg-white border border-border-light rounded-full text-xs text-text-secondary">{{ v }}</span>
          </div>
        </div>

        <!-- Review List -->
        <div class="divide-y divide-border-light">
          <div v-for="review in productReviews" :key="review.id" class="px-6 py-4">
            <div class="flex items-center gap-3 mb-2">
              <div class="w-8 h-8 bg-accent-lighter rounded-full flex items-center justify-center text-accent text-sm font-bold">
                {{ (review.username || 'A').charAt(0).toUpperCase() }}
              </div>
              <div class="flex-1">
                <p class="text-sm font-medium text-primary">{{ review.username }}</p>
                <div class="flex items-center gap-1">
                  <svg v-for="i in 5" :key="i" class="w-3 h-3" :class="i <= Math.round(review.rating) ? 'text-amber-400' : 'text-gray-200'" fill="currentColor" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" /></svg>
                  <span class="text-xs text-text-muted ml-1">{{ formatDate(review.created_at) }}</span>
                </div>
              </div>
            </div>
            <p class="text-sm text-text-secondary ml-11">{{ review.comment }}</p>
          </div>
          <div v-if="!reviewsLoading && productReviews.length === 0" class="px-6 py-12 text-center">
            <svg class="w-12 h-12 mx-auto text-text-muted mb-3" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" /></svg>
            <p class="text-sm text-text-muted">Belum ada ulasan. Klik "Muat Ulasan" untuk mengambil ulasan.</p>
          </div>
        </div>
      </div>

      </template>

      <div v-else class="bg-bg-card rounded-2xl border border-border-light p-12 text-center">
        <h3 class="text-lg font-semibold text-primary mb-2">Data Produk Tidak Tersedia</h3>
        <p class="text-sm text-text-secondary mb-4">Silakan kembali ke dasbor atau muat ulang halaman.</p>
        <router-link to="/dashboard" class="inline-flex items-center px-4 py-2 bg-accent text-white text-sm font-semibold rounded-lg">
          Kembali ke Dasbor
        </router-link>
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
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { useRoute } from 'vue-router'
import { Chart, registerables } from 'chart.js'
import AppHeader from '../components/layout/AppHeader.vue'
import api, { proxyImageUrl } from '../services/api'

Chart.register(...registerables)

const route = useRoute()
const chartCanvas = ref(null)
let chartInstance = null

const product = ref(null)
const allCompetitors = ref([])
const chartData = ref([])
const isLoading = ref(true)
const error = ref(null)

const competitorPage = ref(0)
const COMPETITORS_PER_PAGE = 10
const totalCompetitorPages = computed(() => Math.ceil(allCompetitors.value.length / COMPETITORS_PER_PAGE))
const paginatedCompetitors = computed(() => {
  const start = competitorPage.value * COMPETITORS_PER_PAGE
  return allCompetitors.value.slice(start, start + COMPETITORS_PER_PAGE)
})
const hasChartData = computed(() => chartData.value.length > 0)

const productReviews = ref([])
const reviewSummary = ref(null)
const reviewsLoading = ref(false)

const formatDate = (dateString) => {
  try {
    const date = new Date(dateString)
    return date.toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' })
  } catch { return '' }
}

const fetchReviews = async () => {
  if (!product.value) return
  reviewsLoading.value = true
  try {
    const res = await api.get(`/products/${product.value.id}/reviews?limit=30`)
    productReviews.value = res.data.reviews || []
    reviewSummary.value = res.data.summary || null
  } catch (e) {
    console.error('Gagal memuat ulasan:', e)
  } finally {
    reviewsLoading.value = false
  }
}

const renderChart = async () => {
  await nextTick()
  if (!chartCanvas.value || chartData.value.length === 0) return
  if (chartInstance) chartInstance.destroy()

  const mp = product.value?.marketplace
  const mainColor = mp === 'tiktok' ? '#EC4899' : (mp === 'shopee' ? '#EE4D2D' : '#0D9488')
  const mainBg = mp === 'tiktok' ? 'rgba(236, 72, 153, 0.1)' : (mp === 'shopee' ? 'rgba(238, 77, 45, 0.1)' : 'rgba(13, 148, 136, 0.1)')

  const ctx = chartCanvas.value.getContext('2d')
  chartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels: chartData.value.map(d => d.date || d.hour || ''),
      datasets: [{
        label: 'Estimasi Penjualan',
        data: chartData.value.map(d => d.estimated_sales || d.transactions || 0),
        borderColor: mainColor,
        backgroundColor: mainBg,
        borderWidth: 2.5,
        fill: true,
        tension: 0.4,
        pointRadius: 3,
        pointBackgroundColor: '#ffffff',
        pointBorderColor: mainColor,
        pointBorderWidth: 2,
        pointHoverRadius: 6,
        pointHoverBorderWidth: 3,
      }, {
        label: 'Review Baru',
        data: chartData.value.map(d => d.reviews_delta || 0),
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
      interaction: { intersect: false, mode: 'index' },
      plugins: {
        legend: { display: true, position: 'top', labels: { usePointStyle: true, padding: 15, font: { size: 11 } } },
        tooltip: {
          backgroundColor: '#0F172A', titleColor: '#F8FAFC', bodyColor: '#F8FAFC',
          padding: 12, cornerRadius: 8,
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
        x: { grid: { display: false }, ticks: { color: '#94A3B8', font: { size: 11 }, maxTicksLimit: 10 }, border: { display: false } },
        y: { position: 'left', beginAtZero: true, grid: { color: '#E2E8F0', drawBorder: false }, ticks: { color: '#94A3B8', font: { size: 11 }, callback: (val) => val >= 1000 ? (val / 1000) + 'K' : val }, border: { display: false }, title: { display: true, text: 'Estimasi Penjualan', color: '#94A3B8', font: { size: 11 } } },
        y1: { position: 'right', grid: { display: false }, ticks: { color: '#F59E0B', font: { size: 11 } }, border: { display: false }, title: { display: true, text: 'Review Baru', color: '#F59E0B', font: { size: 11 } } }
      }
    }
  })
}

const loadProduct = async (id) => {
  if (!id || id === 'undefined') {
    error.value = 'ID produk tidak valid.'
    isLoading.value = false
    return
  }
  isLoading.value = true
  error.value = null
  try {
    const res = await api.get(`/products/${id}`)
    if (!res.data || !res.data.product) {
      error.value = 'Data produk tidak ditemukan.'
      return
    }
    product.value = res.data.product
    chartData.value = res.data.chart_data || []
    allCompetitors.value = res.data.competitors || []
    productReviews.value = res.data.reviews || []
    competitorPage.value = 0
  } catch (e) {
    const detail = e.response?.data?.detail
    error.value = Array.isArray(detail) ? detail.map(d => d.msg).join(', ') : (detail || 'Gagal memuat data produk')
  } finally {
    isLoading.value = false
  }
  if (product.value) {
    await nextTick()
    renderChart()
  }
}

watch(() => route.params.id, async (newId) => {
  if (!newId) return
  productReviews.value = []
  reviewSummary.value = null
  await loadProduct(newId)
})

onMounted(async () => {
  await loadProduct(route.params.id)
})
</script>
