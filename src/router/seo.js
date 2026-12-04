/**
 * SEO helpers — updates <title>, meta description, canonical and Open Graph
 * tags on every route change (SPA has a single index.html).
 *
 * NOTE: ganti SITE_URL kalau nanti pindah ke domain sendiri.
 */
export const SITE_URL = 'https://marketradar-web.up.railway.app'

const FALLBACK = {
  title: 'MarketRadar - Analisis Tren Pasar & Riset Produk E-Commerce',
  description:
    'Platform intelijen pasar untuk riset produk, analisis tren penjualan, dan pantau kompetitor di Tokopedia, TikTok Shop, dan Shopee. Mulai riset gratis.',
}

const BY_ROUTE = {
  Home: {
    title:
      'MarketRadar - Analisis Tren Pasar & Riset Produk E-Commerce Real-Time',
    description:
      'Riset produk dan analisis tren pasar real-time dari Tokopedia, TikTok Shop, dan Shopee. Temukan peluang produk tersembunyi, pantau kompetitor, dan unduh laporan Excel.',
  },
  Login: {
    title: 'Masuk - MarketRadar',
    description:
      'Masuk ke akun MarketRadar untuk melanjutkan riset produk dan analisis tren pasar Anda.',
  },
  Register: {
    title: 'Daftar Gratis - MarketRadar',
    description:
      'Buat akun MarketRadar gratis dan mulai riset produk di Tokopedia, TikTok Shop, dan Shopee hari ini.',
  },
  Dashboard: {
    title: 'Dasbor Riset - MarketRadar',
    description:
      'Dasbor hasil analisis pasar MarketRadar: data produk, harga, rating, dan ulasan kompetitor.',
  },
  History: {
    title: 'Arsip & Pusat Data - MarketRadar',
    description:
      'Arsip seluruh riwayat pencarian dan hasil riset produk Anda di MarketRadar.',
  },
  Reports: {
    title: 'Laporan Excel - MarketRadar',
    description:
      'Ekspor hasil analisis tren pasar MarketRadar ke file Excel (.xlsx) yang siap dibagikan.',
  },
  ProductDetail: {
    title: 'Detail Produk - MarketRadar',
    description:
      'Detail data produk, harga, rating, dan ulasan hasil riset di MarketRadar.',
  },
  AdminDashboard: {
    title: 'Admin Panel - MarketRadar',
    description: 'Panel administrasi MarketRadar.',
  },
  Loading: {
    title: 'Memuat Data Pasar - MarketRadar',
    description: 'MarketRadar sedang mengumpulkan data produk terbaru.',
  },
}

function upsertMeta(attr, key, content) {
  if (!content) return
  let el = document.head.querySelector(`meta[${attr}="${key}"]`)
  if (!el) {
    el = document.createElement('meta')
    el.setAttribute(attr, key)
    document.head.appendChild(el)
  }
  el.setAttribute('content', content)
}

function upsertLink(rel, href) {
  let el = document.head.querySelector(`link[rel="${rel}"]`)
  if (!el) {
    el = document.createElement('link')
    el.setAttribute('rel', rel)
    document.head.appendChild(el)
  }
  el.setAttribute('href', href)
}

export function applySeo(routeName, path) {
  const meta = BY_ROUTE[routeName] || FALLBACK
  const url = SITE_URL + (path && path !== '/' ? path : '/')

  document.title = meta.title

  upsertMeta('name', 'description', meta.description)
  upsertMeta('name', 'robots', 'index, follow')

  upsertMeta('property', 'og:type', 'website')
  upsertMeta('property', 'og:site_name', 'MarketRadar')
  upsertMeta('property', 'og:locale', 'id_ID')
  upsertMeta('property', 'og:title', meta.title)
  upsertMeta('property', 'og:description', meta.description)
  upsertMeta('property', 'og:url', url)

  upsertMeta('name', 'twitter:card', 'summary_large_image')
  upsertMeta('name', 'twitter:title', meta.title)
  upsertMeta('name', 'twitter:description', meta.description)

  upsertLink('canonical', url)
}
