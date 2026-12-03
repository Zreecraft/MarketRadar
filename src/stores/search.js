import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../services/api'

export function formatFriendlyError(rawMsg) {
  if (!rawMsg) return ''
  const msg = String(rawMsg)
  const lower = msg.toLowerCase()

  if (lower.includes('jam lalu')) {
    return 'Koneksi ke marketplace sedang terkendala, sehingga data yang tampil adalah data tersimpan sebelumnya.'
  }
  if (lower.includes('tokopedia:') && (lower.includes('tiktok') || lower.includes('shopee:'))) {
    const other = lower.includes('tiktok') ? 'TikTok Shop' : 'Shopee'
    return `Data Tokopedia dan ${other} sedang tidak dapat diambil saat ini. Silakan coba beberapa saat lagi.`
  }
  if (lower.includes('tiktok')) {
    if (lower.includes('kuota') || lower.includes('limit') || lower.includes('usage') || lower.includes('billing') || lower.includes('paid plan')) {
      return 'Kuota layanan TikTok Shop sedang penuh/habis. Gunakan Tokopedia untuk hasil yang lebih stabil.'
    }
    return 'Data TikTok Shop sedang tidak dapat diambil saat ini. Silakan coba lagi atau gunakan Tokopedia.'
  }
  if (lower.includes('shopee:') && (lower.includes('403') || lower.includes('90309999') || lower.includes('menolak') || lower.includes('tidak ada produk') || lower.includes('kuota'))) {
    return 'Data Tokopedia berhasil dimuat. Data Shopee sementara tidak tersedia karena sedang dibatasi oleh sistem Shopee.'
  }
  if (lower.includes('403') || lower.includes('90309999') || lower.includes('menolak akses')) {
    return 'Shopee sedang membatasi akses otomatis saat ini sehingga data Shopee belum bisa diambil. Gunakan Tokopedia untuk hasil yang lebih stabil.'
  }
  if (lower.includes('kuota') || lower.includes('monthly') || lower.includes('limit')) {
    return 'Batas layanan pengambilan data sedang penuh. Silakan coba lagi nanti atau gunakan Tokopedia.'
  }
  if (lower.includes('timeout') || lower.includes('3 menit')) {
    return 'Proses pengambilan data terlalu lama karena marketplace sedang sibuk. Silakan coba lagi sebentar.'
  }
  if (lower.includes('tidak ada produk') || lower.includes('totaldata=0')) {
    return 'Produk untuk kata kunci tersebut tidak ditemukan. Periksa kembali ejaan atau coba kata kunci yang lebih umum.'
  }
  if (lower.includes('terlalu banyak pencarian') || lower.includes('ramai') || lower.includes('batas riset') || lower.includes('tunggu')) {
    return msg
  }
  return 'Terjadi kendala saat mengambil data dari marketplace. Silakan coba lagi beberapa saat lagi.'
}

export const useSearchStore = defineStore('search', () => {
  const searchHistory = ref([])
  const currentSearch = ref(null)
  const currentProducts = ref([])
  const currentMetrics = ref(null)
  const currentChartData = ref([])
  const isLoading = ref(false)
  const syncCount = ref(0)
  const syncingIds = ref([])
  const isSyncing = computed(() => syncCount.value > 0)
  const batchSyncState = ref({ active: false, completed: 0, total: 0 })
  const syncNotice = ref(null)
  let _syncNoticeTimer = null

  function isSyncingId(id) {
    return id != null && syncingIds.value.includes(id)
  }

  function clearSyncNotice() {
    if (_syncNoticeTimer) {
      clearTimeout(_syncNoticeTimer)
      _syncNoticeTimer = null
    }
    syncNotice.value = null
  }

  function _setSyncNotice(type, message, autoClearMs = 0) {
    if (_syncNoticeTimer) {
      clearTimeout(_syncNoticeTimer)
      _syncNoticeTimer = null
    }
    syncNotice.value = { type, message, id: Date.now() }
    if (autoClearMs > 0) {
      _syncNoticeTimer = setTimeout(() => {
        syncNotice.value = null
        _syncNoticeTimer = null
      }, autoClearMs)
    }
  }
  const error = ref(null)
  const scraperError = ref(null)
  const historyError = ref(false)

  const autoCrawlHour = ref(9)
  const autoCrawlKeywords = ref([])

  const reviewSummary = ref(null)
  const lastSyncTime = ref(null)
  const isFallback = ref(false)
  const quotaInfo = ref(null)
  const todayKeywords = ref([])

  async function fetchQuota() {
    try {
      const res = await api.get('/search/quota')
      quotaInfo.value = res.data
      todayKeywords.value = res.data.today_keywords || []
      return res.data
    } catch {
      return null
    }
  }
  const isMerged = ref(false)
  const mergedKeywords = ref([])

  async function fetchHistory() {
    try {
      console.log('[History] Fetching history...')
      const res = await api.get('/history')
      console.log('[History] Response:', res.data.length, 'items')
      searchHistory.value = res.data
      historyError.value = false
    } catch (e) {
      historyError.value = true
      console.error('[History] Error:', e.response?.data?.detail || e.message)
    }
  }

  async function search(keyword, sort_by = 'default', product_limit = 10, review_limit = 10, marketplace = 'tokopedia') {
    isLoading.value = true
    error.value = null
    _setSyncNotice('running', `Mencari "${keyword}" sedang dijalankan...`)
    try {
      console.log('[Search] Searching:', keyword, 'sort_by:', sort_by, 'product_limit:', product_limit, 'review_limit:', review_limit, 'marketplace:', marketplace)
      const res = await api.post('/search', { keyword, sort_by, product_limit, review_limit, marketplace })
      console.log('[Search] Response:', res.data)
      currentSearch.value = {
        id: res.data.search_id,
        keyword: res.data.keyword,
        sort_by: sort_by,
        product_limit: product_limit,
        review_limit: review_limit,
        marketplace: marketplace,
      }
      currentProducts.value = res.data.products
      currentMetrics.value = res.data.metrics
      currentChartData.value = res.data.chart_data
      scraperError.value = res.data.scraper_error || null
      isFallback.value = !!(res.data.scraper_error && res.data.scraper_error.includes('Fallback'))
      lastSyncTime.value = new Date().toISOString()
      console.log('[Search] Products:', currentProducts.value.length, 'Metrics:', currentMetrics.value)
      console.log('[Search] Scraper error:', scraperError.value)
      console.log('[Search] Fallback mode:', isFallback.value)
      await fetchHistory()
      fetchQuota()
      if (res.data?.scraper_error && (!res.data?.products || res.data.products.length === 0)) {
        _setSyncNotice('error', formatFriendlyError(res.data.scraper_error), 6000)
      } else {
        const cnt = res.data?.products?.length ?? 0
        _setSyncNotice('success', `Pencarian "${keyword}" selesai (${cnt} produk).`, 5000)
      }
      return res.data
    } catch (e) {
      const msg = e.response?.data?.detail || 'Gagal melakukan pencarian. Pastikan backend berjalan.'
      error.value = msg
      _setSyncNotice('error', msg, 6000)
      console.error('[Search] Error:', msg)
      throw e
    } finally {
      isLoading.value = false
    }
  }

  async function openSearch(searchId) {
    isLoading.value = true
    error.value = null
    scraperError.value = null
    try {
      const res = await api.get(`/history/${searchId}`)
      currentSearch.value = {
        id: res.data.search.id,
        keyword: res.data.search.keyword,
        category: res.data.search.category,
        segment: res.data.search.segment,
        marketplace: res.data.search.marketplace,
      }
      currentProducts.value = res.data.products
      currentMetrics.value = {
        total_products: res.data.search.total_products,
        avg_price: res.data.search.avg_price,
        market_volume: res.data.search.market_volume,
        top_velocity: res.data.search.top_velocity,
      }
      currentChartData.value = res.data.chart_data || []
      lastSyncTime.value = res.data.search.last_crawled_at || null
    } catch (e) {
      error.value = e.response?.data?.detail || 'Gagal membuka riwayat'
      console.error('Open search error:', e)
    } finally {
      isLoading.value = false
    }
  }

  async function deleteSearch(searchId) {
    try {
      await api.delete(`/history/${searchId}`)
      searchHistory.value = searchHistory.value.filter(h => h.id !== searchId)
    } catch (e) {
      console.error('Gagal menghapus riwayat:', e)
    }
  }

  async function clearHistory() {
    try {
      await api.delete('/history')
      searchHistory.value = []
    } catch (e) {
      console.error('Gagal menghapus semua riwayat:', e)
    }
  }

  function clearError() {
    error.value = null
  }

  function setCurrentSearch(search) {
    currentSearch.value = search
  }

  async function syncSearch(searchId, marketplace = '', options = {}) {
    const { silentNotice = false, label = '' } = options
    if (isSyncingId(searchId)) {
      if (!silentNotice) {
        _setSyncNotice('running', 'Sinkronisasi sedang dijalankan, mohon tunggu...')
      }
      return null
    }
    syncingIds.value = [...syncingIds.value, searchId]
    syncCount.value++
    if (!silentNotice) {
      const targetText = label ? `untuk "${label}" ` : ''
      _setSyncNotice('running', `Sinkronisasi ${targetText}sedang dijalankan...`)
    }
    try {
      console.log('[Sync] Syncing search:', searchId, 'marketplace:', marketplace || 'default')
      const body = marketplace ? { marketplace } : {}
      const res = await api.post(`/search/${searchId}/sync`, body)
      console.log('[Sync] Response:', res.data)
      if (currentSearch.value?.id === searchId) {
        currentProducts.value = res.data.products
        currentMetrics.value = res.data.metrics
        currentChartData.value = res.data.chart_data
        scraperError.value = res.data.scraper_error || null
      }
      lastSyncTime.value = new Date().toISOString()
      await fetchHistory()
      if (!silentNotice) {
        if (res.data?.scraper_error) {
          _setSyncNotice('error', formatFriendlyError(res.data.scraper_error), 6000)
        } else {
          const count = res.data?.products?.length ?? 0
          _setSyncNotice('success', `Sinkronisasi telah selesai (${count} produk diperbarui).`, 5000)
        }
      }
      return res.data
    } catch (e) {
      const msg = e.response?.data?.detail || 'Gagal melakukan sync data.'
      console.error('[Sync] Error:', msg)
      if (!silentNotice) {
        _setSyncNotice('error', `Sinkronisasi gagal: ${msg}`, 6000)
      }
      throw e
    } finally {
      syncingIds.value = syncingIds.value.filter(id => id !== searchId)
      syncCount.value = Math.max(0, syncCount.value - 1)
    }
  }

  async function syncBatch(idsToSync, marketplace = '') {
    if (!idsToSync?.length || batchSyncState.value.active) {
      return { synced: 0, failed: 0, total: 0 }
    }
    const total = idsToSync.length
    let completed = 0
    let synced = 0
    let failed = 0

    batchSyncState.value = { active: true, completed: 0, total }
    _setSyncNotice('running', `Sinkronisasi batch sedang dijalankan (0/${total})...`)

    const promises = idsToSync.map(async (id) => {
      try {
        const res = await syncSearch(id, marketplace, { silentNotice: true })
        if (res?.scraper_error) {
          failed++
        } else {
          synced++
        }
      } catch (e) {
        failed++
      } finally {
        completed++
        batchSyncState.value = { active: true, completed, total }
        _setSyncNotice('running', `Sinkronisasi batch sedang dijalankan (${completed}/${total})...`)
      }
    })

    await Promise.allSettled(promises)
    batchSyncState.value = { active: false, completed, total }

    if (failed === 0) {
      _setSyncNotice('success', `Sinkronisasi telah selesai (${synced}/${total} keyword berhasil).`, 5000)
    } else if (synced === 0) {
      _setSyncNotice('error', `Sinkronisasi gagal (${failed}/${total} keyword gagal).`, 6000)
    } else {
      _setSyncNotice('error', `Sinkronisasi selesai sebagian: ${synced} berhasil, ${failed} gagal.`, 6000)
    }

    return { synced, failed, total }
  }

  async function mergeSearches(searchIds) {
    isLoading.value = true
    error.value = null
    try {
      console.log('[Merge] Merging searches:', searchIds)
      const res = await api.post('/merge', { search_ids: searchIds })
      console.log('[Merge] Response:', res.data)
      currentSearch.value = {
        id: null,
        keyword: res.data.keywords.join(' + '),
      }
      currentProducts.value = res.data.products
      currentMetrics.value = res.data.metrics
      currentChartData.value = res.data.chart_data
      lastSyncTime.value = res.data.merged_at
      isMerged.value = true
      mergedKeywords.value = res.data.keywords
      return res.data
    } catch (e) {
      const msg = e.response?.data?.detail || 'Gagal menggabungkan data.'
      console.error('[Merge] Error:', msg)
      error.value = msg
      throw e
    } finally {
      isLoading.value = false
    }
  }

  function clearMerge() {
    isMerged.value = false
    mergedKeywords.value = []
  }

  async function fetchReviewSummary(productId, limit = 10) {
    try {
      console.log('[Reviews] Fetching summary for product:', productId, 'limit:', limit)
      const res = await api.get(`/products/${productId}/reviews?limit=${limit}`)
      console.log('[Reviews] Response:', res.data)
      reviewSummary.value = res.data.summary || null
      return res.data
    } catch (e) {
      console.error('[Reviews] Error:', e.response?.data?.detail || e.message)
      reviewSummary.value = null
      return null
    }
  }

  async function submitReport(errorType, details) {
    try {
      console.log('[Reports] Submitting:', errorType)
      const res = await api.post('/reports', { error_type: errorType, details })
      console.log('[Reports] Response:', res.data)
      return res.data
    } catch (e) {
      const msg = e.response?.data?.detail || 'Gagal mengirim laporan.'
      console.error('[Reports] Error:', msg)
      throw e
    }
  }

  async function scrapeKeyword(keyword, sort_by = 'default', product_limit = 10, review_limit = 10, marketplace = 'tokopedia') {
    isLoading.value = true
    error.value = null
    try {
      console.log('[Scrape] Crawling:', keyword, 'sort_by:', sort_by, 'product_limit:', product_limit, 'review_limit:', review_limit, 'marketplace:', marketplace)
      const res = await api.post('/search', { keyword, sort_by, product_limit, review_limit, marketplace })
      console.log('[Scrape] Response:', res.data)
      currentSearch.value = {
        id: res.data.search_id,
        keyword: res.data.keyword,
        sort_by: sort_by,
        product_limit: product_limit,
        review_limit: review_limit,
        marketplace: marketplace,
      }
      currentProducts.value = res.data.products
      currentMetrics.value = res.data.metrics
      currentChartData.value = res.data.chart_data
      scraperError.value = res.data.scraper_error || null
      isFallback.value = !!(res.data.scraper_error && res.data.scraper_error.includes('Fallback'))
      lastSyncTime.value = new Date().toISOString()
      await fetchHistory()
      fetchQuota()
      return res.data
    } catch (e) {
      const msg = e.response?.data?.detail || 'Gagal melakukan crawl.'
      error.value = msg
      console.error('[Scrape] Error:', msg)
      throw e
    } finally {
      isLoading.value = false
    }
  }

  async function fetchAutoCrawlSettings() {
    try {
      const res = await api.get('/search/auto-crawl/settings')
      autoCrawlHour.value = res.data.crawl_hour
      autoCrawlKeywords.value = res.data.keywords
    } catch (e) {
      console.error('[AutoCrawl] Fetch error:', e)
    }
  }

  async function saveAutoCrawlSettings() {
    try {
      const keywords = autoCrawlKeywords.value.map(kw => ({
        search_id: kw.search_id,
        auto_crawl: kw.auto_crawl,
      }))
      await api.put('/search/auto-crawl/settings', {
        crawl_hour: autoCrawlHour.value,
        keywords,
      })
      await fetchAutoCrawlSettings()
    } catch (e) {
      console.error('[AutoCrawl] Save error:', e)
      throw e
    }
  }

  function toggleAutoCrawlKeyword(searchId) {
    const kw = autoCrawlKeywords.value.find(k => k.search_id === searchId)
    if (kw) {
      kw.auto_crawl = !kw.auto_crawl
    }
  }

  return {
    searchHistory,
    currentSearch,
    currentProducts,
    currentMetrics,
    currentChartData,
    isLoading,
    isSyncing,
    syncingIds,
    isSyncingId,
    batchSyncState,
    syncNotice,
    clearSyncNotice,
    error,
    scraperError,
    historyError,
    autoCrawlHour,
    autoCrawlKeywords,
    reviewSummary,
    lastSyncTime,
    isFallback,
    quotaInfo,
    todayKeywords,
    fetchQuota,
    isMerged,
    mergedKeywords,
    fetchHistory,
    search,
    openSearch,
    deleteSearch,
    clearHistory,
    clearError,
    setCurrentSearch,
    syncSearch,
    syncBatch,
    mergeSearches,
    clearMerge,
    fetchReviewSummary,
    submitReport,
    scrapeKeyword,
    fetchAutoCrawlSettings,
    saveAutoCrawlSettings,
    toggleAutoCrawlKeyword,
  }
})
