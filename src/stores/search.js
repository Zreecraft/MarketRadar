import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useSearchStore = defineStore('search', () => {
  const searchHistory = ref(JSON.parse(localStorage.getItem('searchHistory') || '[]'))
  const currentSearch = ref(null)
  const isLoading = ref(false)

  function addToHistory(searchData) {
    const exists = searchHistory.value.find(h => h.keyword === searchData.keyword)
    if (!exists) {
      searchHistory.value.unshift({
        id: Date.now(),
        keyword: searchData.keyword,
        category: searchData.category || 'Semua Kategori',
        segment: searchData.segment || 'Semua Segmen',
        date: new Date().toISOString(),
        productCount: 0
      })
      saveHistory()
    }
  }

  function removeFromHistory(id) {
    searchHistory.value = searchHistory.value.filter(h => h.id !== id)
    saveHistory()
  }

  function clearHistory() {
    searchHistory.value = []
    saveHistory()
  }

  function saveHistory() {
    localStorage.setItem('searchHistory', JSON.stringify(searchHistory.value))
  }

  function setCurrentSearch(search) {
    currentSearch.value = search
  }

  return { 
    searchHistory, 
    currentSearch, 
    isLoading,
    addToHistory, 
    removeFromHistory, 
    clearHistory,
    setCurrentSearch 
  }
})
