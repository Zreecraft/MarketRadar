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
  const error = ref(null)
  const scraperError = ref(null)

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

  return {
    searchHistory,
    currentSearch,
    currentProducts,
    currentMetrics,
    currentChartData,
    isLoading,
    error,
    scraperError,
    fetchHistory,
    search,
    openSearch,
    deleteSearch,
    clearHistory,
    clearError,
    setCurrentSearch,
  }
})
