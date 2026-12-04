<template>
  <div class="min-h-screen flex flex-col bg-bg-main">
    <!-- Public header -->
    <header class="bg-bg-card border-b border-border-color sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between items-center h-16">
          <router-link to="/" class="flex items-center gap-2.5">
            <img src="../assets/logo.svg" alt="MarketRadar" class="w-9 h-9 rounded-xl" />
            <span class="text-primary font-bold text-xl tracking-tight">MarketRadar</span>
          </router-link>

          <nav class="hidden md:flex items-center gap-1">
            <a href="#fitur" class="px-4 py-2 text-sm font-medium rounded-lg text-text-secondary hover:text-primary hover:bg-gray-50 transition-colors">Fitur</a>
            <a href="#cara-kerja" class="px-4 py-2 text-sm font-medium rounded-lg text-text-secondary hover:text-primary hover:bg-gray-50 transition-colors">Cara Kerja</a>
            <a href="#pasar" class="px-4 py-2 text-sm font-medium rounded-lg text-text-secondary hover:text-primary hover:bg-gray-50 transition-colors">Marketplace</a>
            <a href="#faq" class="px-4 py-2 text-sm font-medium rounded-lg text-text-secondary hover:text-primary hover:bg-gray-50 transition-colors">FAQ</a>
          </nav>

          <div class="flex items-center gap-2">
            <router-link
              to="/login"
              class="px-4 py-2 text-sm font-medium rounded-lg text-text-secondary hover:text-primary hover:bg-gray-50 transition-colors"
            >
              Masuk
            </router-link>
            <router-link
              to="/register"
              class="px-4 py-2.5 sm:px-5 py-2 text-sm font-semibold rounded-lg bg-accent text-white hover:bg-accent-hover transition-colors"
            >
              Daftar Gratis
            </router-link>
          </div>
        </div>
      </div>
    </header>

    <main class="flex-1">
      <!-- Hero -->
      <section class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-16 pb-14 text-center">
        <div class="inline-flex items-center gap-2.5 bg-accent-lighter px-4 py-2 rounded-full text-sm text-accent font-medium mb-6">
          <span class="relative flex h-2.5 w-2.5">
            <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-accent opacity-75"></span>
            <span class="relative inline-flex rounded-full h-2.5 w-2.5 bg-accent"></span>
          </span>
          Engine Aktif &bull; 12,450 Data Produk Dipantau Hari Ini
        </div>

        <h1 class="text-4xl md:text-5xl font-bold text-primary leading-tight mb-5">
          Analisis Tren Pasar &amp; Riset Produk E-Commerce Secara Real-Time
        </h1>

        <p class="text-text-secondary text-lg max-w-3xl mx-auto mb-8">
          MarketRadar adalah platform intelijen pasar untuk riset produk, analisis tren penjualan, dan
          pantau kompetitor di Tokopedia, TikTok Shop, serta Shopee. Temukan peluang produk tersembunyi
          dan ambil keputusan bisnis berdasarkan data — bukan tebakan.
        </p>

        <div class="flex flex-col sm:flex-row items-center justify-center gap-3 mb-12">
          <router-link
            to="/register"
            class="w-full sm:w-auto px-8 py-4 rounded-xl bg-accent text-white font-semibold hover:bg-accent-hover transition-colors shadow-elevated"
          >
            Mulai Riset Gratis
          </router-link>
          <router-link
            to="/login"
            class="w-full sm:w-auto px-8 py-4 rounded-xl bg-bg-card border border-border-color text-primary font-semibold hover:border-accent hover:text-accent transition-colors"
          >
            Masuk ke Dasbor
          </router-link>
        </div>

        <dl class="grid grid-cols-2 md:grid-cols-4 gap-4 max-w-4xl mx-auto">
          <div v-for="stat in stats" :key="stat.label" class="bg-bg-card border border-border-light rounded-2xl p-5 shadow-card">
            <dt class="text-2xl font-bold text-primary">{{ stat.value }}</dt>
            <dd class="text-xs text-text-secondary mt-1">{{ stat.label }}</dd>
          </div>
        </dl>
      </section>

      <!-- Marketplace -->
      <section id="pasar" class="bg-bg-card border-y border-border-light py-12">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <p class="text-xs uppercase tracking-widest text-text-muted font-semibold mb-5">
            Data marketplace Indonesia
          </p>
          <div class="flex flex-wrap items-center justify-center gap-3">
            <span v-for="m in marketplaces" :key="m" class="px-5 py-2.5 rounded-full bg-bg-main border border-border-color text-sm font-medium text-text-secondary">
              {{ m }}
            </span>
          </div>
        </div>
      </section>

      <!-- Fitur -->
      <section id="fitur" class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div class="text-center max-w-2xl mx-auto mb-12">
          <h2 class="text-3xl font-bold text-primary mb-3">Fitur Riset Pasar Lengkap</h2>
          <p class="text-text-secondary">
            Semua yang dibutuhkan seller, dropshipper, dan tim riset produk untuk membaca pasar lebih cepat.
          </p>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          <article v-for="f in features" :key="f.title" class="bg-bg-card border border-border-light rounded-2xl p-6 shadow-card hover:shadow-card-hover transition-shadow">
            <div class="w-11 h-11 rounded-xl bg-accent-lighter flex items-center justify-center mb-4" v-html="f.icon"></div>
            <h3 class="font-semibold text-primary mb-2">{{ f.title }}</h3>
            <p class="text-sm text-text-secondary leading-relaxed">{{ f.body }}</p>
          </article>
        </div>
      </section>

      <!-- Cara kerja -->
      <section id="cara-kerja" class="bg-bg-card border-y border-border-light py-16">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div class="text-center max-w-2xl mx-auto mb-12">
            <h2 class="text-3xl font-bold text-primary mb-3">Cara Kerja MarketRadar</h2>
            <p class="text-text-secondary">Tiga langkah dari keyword mentah menjadi keputusan bisnis.</p>
          </div>

          <ol class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <li v-for="(s, i) in steps" :key="s.title" class="relative bg-bg-main border border-border-light rounded-2xl p-6">
              <span class="inline-flex items-center justify-center w-8 h-8 rounded-full bg-accent text-white text-sm font-bold mb-4">
                {{ i + 1 }}
              </span>
              <h3 class="font-semibold text-primary mb-2">{{ s.title }}</h3>
              <p class="text-sm text-text-secondary leading-relaxed">{{ s.body }}</p>
            </li>
          </ol>
        </div>
      </section>

      <!-- FAQ -->
      <section id="faq" class="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div class="text-center mb-10">
          <h2 class="text-3xl font-bold text-primary mb-3">Pertanyaan yang Sering Diajukan</h2>
          <p class="text-text-secondary">Jawaban singkat seputar cara kerja MarketRadar.</p>
        </div>

        <div class="space-y-3">
          <details v-for="item in faqs" :key="item.q" class="group bg-bg-card border border-border-light rounded-xl overflow-hidden shadow-card">
            <summary class="cursor-pointer list-none px-5 py-4 flex items-center justify-between gap-4 font-medium text-primary hover:text-accent transition-colors">
              {{ item.q }}
              <svg class="w-5 h-5 flex-shrink-0 text-text-muted transition-transform group-open:rotate-45" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
              </svg>
            </summary>
            <p class="px-5 pb-4 text-sm text-text-secondary leading-relaxed">{{ item.a }}</p>
          </details>
        </div>
      </section>

      <!-- CTA -->
      <section class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-16">
        <div class="rounded-3xl bg-primary px-6 py-12 text-center">
          <h2 class="text-2xl md:text-3xl font-bold text-white mb-3">
            Siap membaca pasar sebelum kompetitor?
          </h2>
          <p class="text-slate-300 max-w-2xl mx-auto mb-7">
            Buat akun gratis dan mulai analisis tren produk pertama Anda hari ini.
          </p>
          <router-link
            to="/register"
            class="inline-block px-8 py-4 rounded-xl bg-accent text-white font-semibold hover:bg-accent-hover transition-colors"
          >
            Daftar Gratis Sekarang
          </router-link>
        </div>
      </section>
    </main>

    <footer class="border-t border-border-light bg-bg-card">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div class="flex flex-col md:flex-row md:items-start md:justify-between gap-8">
          <div class="max-w-sm">
            <router-link to="/" class="flex items-center gap-2.5 mb-3">
              <img src="../assets/logo.svg" alt="MarketRadar" class="w-8 h-8 rounded-xl" />
              <span class="text-primary font-bold text-lg">MarketRadar</span>
            </router-link>
            <p class="text-sm text-text-secondary leading-relaxed">
              Platform intelijen pasar untuk analisis tren, riset produk, dan pemantauan kompetitor
              di marketplace Indonesia.
            </p>
          </div>

          <nav class="grid grid-cols-2 gap-x-10 gap-y-2 text-sm">
            <router-link to="/login" class="text-text-secondary hover:text-accent transition-colors">Masuk</router-link>
            <router-link to="/register" class="text-text-secondary hover:text-accent transition-colors">Daftar</router-link>
            <a href="#fitur" class="text-text-secondary hover:text-accent transition-colors">Fitur</a>
            <a href="#cara-kerja" class="text-text-secondary hover:text-accent transition-colors">Cara Kerja</a>
            <a href="#faq" class="text-text-secondary hover:text-accent transition-colors">FAQ</a>
            <a href="https://t.me/MarketRadarIDBot" target="_blank" rel="noopener noreferrer" class="text-text-secondary hover:text-accent transition-colors">Bot Telegram</a>
          </nav>
        </div>

        <p class="mt-8 pt-6 border-t border-border-light text-center text-xs text-text-muted">
          &copy; 2024 MarketRadar. All rights reserved.
        </p>
      </div>
    </footer>
  </div>
</template>

<script setup>
const stats = [
  { value: '12.450+', label: 'Produk dipantau' },
  { value: '3', label: 'Marketplace terhubung' },
  { value: 'Real-time', label: 'Pembaruan data' },
  { value: 'Excel', label: 'Laporan siap unduh' },
]

const marketplaces = ['Tokopedia', 'TikTok Shop', 'Shopee']

const features = [
  {
    title: 'Analisis Tren Pasar',
    body: 'Lihat produk mana yang sedang naik daun berdasarkan jumlah ulasan, rating, dan laju penjualan harian.',
    icon: '<svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" /></svg>',
  },
  {
    title: 'Riset Produk Cepat',
    body: 'Cukup ketik keyword, MarketRadar mengumpulkan data produk, harga, rating, dan ulasan dalam hitungan detik.',
    icon: '<svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-4.35-4.35M17 11a6 6 0 11-12 0 6 6 0 0112 0z" /></svg>',
  },
  {
    title: 'Pantau Kompetitor',
    body: 'Bandingkan harga, jumlah penjualan, dan strategi ulasan pesaing langsung dari satu dasbor.',
    icon: '<svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a4 4 0 00-3-3.87M9 20H4v-2a4 4 0 013-3.87m6-3.13a4 4 0 100-8 4 4 0 000 8z" /></svg>',
  },
  {
    title: 'Arsip & Riwayat Pencarian',
    body: 'Semua riset tersimpan otomatis. Buka kembali kapan saja tanpa perlu mengulang pencarian dari awal.',
    icon: '<svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>',
  },
  {
    title: 'Laporan Excel',
    body: 'Ekspor hasil analisis ke file Excel (.xlsx) yang rapi untuk dibagikan ke tim atau klien.',
    icon: '<svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-6m4 6V7m4 10v-4M4 4h16v16H4z" /></svg>',
  },
  {
    title: 'Bot Telegram @MarketRadarIDBot',
    body: 'Ketik /cari <keyword> langsung di chat Telegram untuk riset cepat tanpa membuka browser.',
    icon: '<svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" /></svg>',
  },
]

const steps = [
  {
    title: 'Masukkan keyword produk',
    body: 'Tulis produk yang ingin diteliti, misalnya "Helm Bogo Retro" atau "Kemeja Linen", lalu pilih marketplace.',
  },
  {
    title: 'MarketRadar mengumpulkan data',
    body: 'Engine kami menarik data produk, harga, rating, jumlah ulasan, dan sinyal tren dari marketplace terpilih.',
  },
  {
    title: 'Baca sinyal & ambil keputusan',
    body: 'Sortir, bandingkan, dan ekspor ke Excel. Anda tahu produk mana yang layak dijual sebelum memesan stok.',
  },
]

const faqs = [
  {
    q: 'Apa itu MarketRadar?',
    a: 'MarketRadar adalah platform intelijen pasar berbasis web yang membantu seller e-commerce menganalisis tren produk, meriset kompetitor, dan memantau data penjualan dari Tokopedia, TikTok Shop, dan Shopee secara real-time.',
  },
  {
    q: 'Marketplace apa saja yang didukung?',
    a: 'Saat ini MarketRadar mendukung Tokopedia, TikTok Shop, dan Shopee. Anda dapat memilih satu marketplace atau menggabungkan data Tokopedia dan TikTok Shop dalam satu hasil pencarian.',
  },
  {
    q: 'Berapa biaya menggunakan MarketRadar?',
    a: 'Anda dapat mendaftar dan melakukan riset awal secara gratis. Kuota riset keyword baru diperbarui setiap hari, sehingga Anda bisa mencoba fiturnya tanpa biaya di awal.',
  },
  {
    q: 'Apakah data yang ditampilkan real-time?',
    a: 'Ya. Engine MarketRadar memantau perubahan data produk secara berkala dan menampilkan status engine aktif beserta jumlah data yang sedang dipantau di halaman utama.',
  },
  {
    q: 'Apakah ada bot Telegram?',
    a: 'Ada. Bot Telegram @MarketRadarIDBot memungkinkan Anda menjalankan riset langsung dari chat dengan perintah /cari <keyword> tanpa perlu membuka browser.',
  },
  {
    q: 'Apakah hasil analisis bisa diunduh?',
    a: 'Bisa. Seluruh hasil riset dapat diekspor ke format Excel (.xlsx) melalui menu Laporan Excel, dan seluruh riwayat pencarian tersimpan di menu Arsip & Pusat Data.',
  },
]
</script>
