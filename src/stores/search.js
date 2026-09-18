import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../services/api'

export const useSearchStore = defineStore('search', () => {
  const searchHistory = ref([])
  const currentSearch = ref(null)
  const currentProducts = ref([])
  const currentMetrics = ref(null)
  const currentChartData = ref([])
  const isLoading = ref(false)
  const isSyncing = ref(false)
  const error = ref(null)
  const scraperError = ref(null)

  const autoCrawlHour = ref(9)
  const autoCrawlKeywords = ref([])

  const reviewSummary = ref(null)
  const lastSyncTime = ref(null)
  const isFallback = ref(false)

  async function fetchHistory() {
    try {
      console.log('[History] Fetching history...')
      const res = await api.get('/history')
      console.log('[History] Response:', res.data.length, 'items')
      searchHistory.value = res.data
    } catch (e) {
      console.error('[History] Error:', e.response?.data?.detail || e.message)
    }
  }

  async function search(keyword, category = '', segment = '', limit = 10) {
    isLoading.value = true
    error.value = null
    try {
      console.log('[Search] Searching:', keyword, 'limit:', limit)
      const res = await api.post('/search', { keyword, category, segment, limit })
      console.log('[Search] Response:', res.data)
      currentSearch.value = {
        id: res.data.search_id,
        keyword: res.data.keyword,
        category: category || 'Semua Kategori',
        segment: segment || 'Semua Segmen',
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
      return res.data
    } catch (e) {
      const msg = e.response?.data?.detail || 'Gagal melakukan pencarian. Pastikan backend berjalan.'
      error.value = msg
      console.error('[Search] Error:', msg)
      throw e
    } finally {
      isLoading.value = false
    }
  }

  async function openSearch(searchId) {
    isLoading.value = true
    error.value = null
    try {
      const res = await api.get(`/history/${searchId}`)
      currentSearch.value = {
        id: res.data.search.id,
        keyword: res.data.search.keyword,
        category: res.data.search.category,
        segment: res.data.search.segment,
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

  async function syncSearch(searchId) {
    isSyncing.value = true
    try {
      console.log('[Sync] Syncing search:', searchId)
      const res = await api.post(`/search/${searchId}/sync`)
      console.log('[Sync] Response:', res.data)
      currentProducts.value = res.data.products
      currentMetrics.value = res.data.metrics
      currentChartData.value = res.data.chart_data
      lastSyncTime.value = new Date().toISOString()
      await fetchHistory()
      return res.data
    } catch (e) {
      const msg = e.response?.data?.detail || 'Gagal melakukan sync data.'
      console.error('[Sync] Error:', msg)
      throw e
    } finally {
      isSyncing.value = false
    }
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

  async function scrapeKeyword(keyword, limit = 10) {
    isLoading.value = true
    error.value = null
    try {
      console.log('[Scrape] Crawling:', keyword, 'limit:', limit)
      const res = await api.post('/search', { keyword, limit })
      console.log('[Scrape] Response:', res.data)
      currentSearch.value = {
        id: res.data.search_id,
        keyword: res.data.keyword,
        category: 'Semua Kategori',
        segment: 'Semua Segmen',
      }
      currentProducts.value = res.data.products
      currentMetrics.value = res.data.metrics
      currentChartData.value = res.data.chart_data
      scraperError.value = res.data.scraper_error || null
      isFallback.value = !!(res.data.scraper_error && res.data.scraper_error.includes('Fallback'))
      lastSyncTime.value = new Date().toISOString()
      await fetchHistory()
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
    error,
    scraperError,
    autoCrawlHour,
    autoCrawlKeywords,
    reviewSummary,
    lastSyncTime,
    isFallback,
    fetchHistory,
    search,
    openSearch,
    deleteSearch,
    clearHistory,
    clearError,
    setCurrentSearch,
    syncSearch,
    fetchReviewSummary,
    submitReport,
    scrapeKeyword,
    fetchAutoCrawlSettings,
    saveAutoCrawlSettings,
    toggleAutoCrawlKeyword,
  }
})
