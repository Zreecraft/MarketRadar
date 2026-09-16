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

  async function search(keyword, category = '', segment = '') {
    isLoading.value = true
    error.value = null
    try {
      console.log('[Search] Searching:', keyword)
      const res = await api.post('/search', { keyword, category, segment })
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
      console.log('[Search] Products:', currentProducts.value.length, 'Metrics:', currentMetrics.value)
      console.log('[Search] Scraper error:', scraperError.value)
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
    fetchHistory,
    search,
    openSearch,
    deleteSearch,
    clearHistory,
    clearError,
    setCurrentSearch,
    syncSearch,
    fetchAutoCrawlSettings,
    saveAutoCrawlSettings,
    toggleAutoCrawlKeyword,
  }
})
