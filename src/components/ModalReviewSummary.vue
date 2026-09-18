<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="show" class="fixed inset-0 z-50 flex items-center justify-center p-4" @click.self="$emit('close')">
        <div class="fixed inset-0 bg-black/50 backdrop-blur-sm transition-opacity"></div>
        <div class="relative bg-white rounded-2xl shadow-2xl w-full max-w-lg max-h-[85vh] overflow-hidden z-10 transform transition-all">
          <div class="flex items-center justify-between px-6 py-4 border-b border-gray-100">
            <h3 class="text-lg font-bold text-gray-900">Ringkasan Ulasan Produk</h3>
            <button @click="$emit('close')" class="w-8 h-8 flex items-center justify-center rounded-lg hover:bg-gray-100 transition-colors">
              <svg class="w-5 h-5 text-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
            </button>
          </div>

          <div class="overflow-y-auto max-h-[calc(85vh-140px)] p-6">
            <div v-if="loading" class="space-y-4">
              <div class="h-20 bg-gray-100 rounded-xl animate-pulse"></div>
              <div class="h-40 bg-gray-100 rounded-xl animate-pulse"></div>
              <div class="h-24 bg-gray-100 rounded-xl animate-pulse"></div>
            </div>

            <div v-else-if="summary">
              <div class="flex items-center gap-6 mb-6 p-4 bg-gradient-to-r from-amber-50 to-orange-50 rounded-xl">
                <div class="text-center">
                  <p class="text-4xl font-bold text-amber-500">{{ summary.average_rating }}</p>
                  <div class="flex items-center gap-0.5 mt-1">
                    <svg v-for="i in 5" :key="i" class="w-4 h-4" :class="i <= Math.round(summary.average_rating) ? 'text-amber-400 fill-current' : 'text-gray-300 fill-current'" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" /></svg>
                  </div>
                </div>
                <div class="h-12 w-px bg-amber-200"></div>
                <div>
                  <p class="text-sm text-gray-500">Total Ulasan</p>
                  <p class="text-2xl font-bold text-gray-900">{{ summary.total_reviews }}</p>
                </div>
              </div>

              <div class="mb-6">
                <h4 class="text-sm font-semibold text-gray-700 mb-3">Distribusi Rating</h4>
                <div class="space-y-2">
                  <div v-for="star in [5, 4, 3, 2, 1]" :key="star" class="flex items-center gap-3">
                    <span class="text-xs font-medium text-gray-500 w-12">{{ star }} Bintang</span>
                    <div class="flex-1 h-3 bg-gray-100 rounded-full overflow-hidden">
                      <div class="h-full rounded-full transition-all duration-500"
                        :class="star >= 4 ? 'bg-amber-400' : star === 3 ? 'bg-orange-400' : 'bg-red-400'"
                        :style="{ width: getBarWidth(star) + '%' }"></div>
                    </div>
                    <span class="text-xs font-semibold text-gray-600 w-8 text-right">{{ summary.rating_breakdown[star] || 0 }}</span>
                  </div>
                </div>
              </div>

              <div v-if="summary.top_variants && summary.top_variants.length > 0" class="mb-6">
                <h4 class="text-sm font-semibold text-gray-700 mb-3">Varian Terpopuler</h4>
                <div class="flex flex-wrap gap-2">
                  <span v-for="variant in summary.top_variants" :key="variant" class="px-3 py-1 bg-teal-50 text-teal-700 text-xs font-medium rounded-full border border-teal-200">
                    {{ variant }}
                  </span>
                </div>
              </div>

              <div v-if="summary.recent_snippets && summary.recent_snippets.length > 0">
                <h4 class="text-sm font-semibold text-gray-700 mb-3">Cuplikan Ulasan Terbaru</h4>
                <div class="space-y-2">
                  <div v-for="(snippet, idx) in summary.recent_snippets" :key="idx" class="p-3 bg-gray-50 rounded-lg border border-gray-100">
                    <p class="text-sm text-gray-600 italic">"{{ snippet }}"</p>
                  </div>
                </div>
              </div>

              <div v-if="!summary.total_reviews" class="text-center py-8">
                <p class="text-gray-400 text-sm">Belum ada data ulasan.</p>
              </div>
            </div>
          </div>

          <div class="flex items-center justify-between px-6 py-4 border-t border-gray-100 bg-gray-50">
            <div class="flex items-center gap-2">
              <label class="text-xs text-gray-500">Tampilkan:</label>
              <select v-model="selectedLimit" @change="fetchData" class="px-2 py-1 text-xs border border-gray-200 rounded-lg bg-white focus:ring-2 focus:ring-teal-500 outline-none">
                <option :value="5">5 Ulasan</option>
                <option :value="10">10 Ulasan</option>
                <option :value="15">15 Ulasan</option>
              </select>
            </div>
            <button @click="$emit('close')" class="px-4 py-2 text-sm font-medium text-gray-600 hover:bg-gray-200 rounded-lg transition-colors">
              Tutup
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useSearchStore } from '../stores/search'

const props = defineProps({
  show: Boolean,
  productId: [Number, String],
})

defineEmits(['close'])

const searchStore = useSearchStore()
const loading = ref(false)
const selectedLimit = ref(10)
const summary = ref(null)

const getBarWidth = (star) => {
  if (!summary.value || !summary.value.total_reviews) return 0
  const count = summary.value.rating_breakdown[star] || 0
  return (count / summary.value.total_reviews) * 100
}

const fetchData = async () => {
  if (!props.productId) return
  loading.value = true
  try {
    const result = await searchStore.fetchReviewSummary(props.productId, selectedLimit.value)
    summary.value = result?.summary || null
  } catch (e) {
    console.error('Failed to fetch review summary:', e)
    summary.value = null
  } finally {
    loading.value = false
  }
}

watch(() => props.show, (val) => {
  if (val && props.productId) {
    fetchData()
  }
})

watch(() => props.productId, (val) => {
  if (val && props.show) {
    fetchData()
  }
})
</script>

<style scoped>
.modal-enter-active, .modal-leave-active {
  transition: opacity 0.2s ease;
}
.modal-enter-active .relative, .modal-leave-active .relative {
  transition: transform 0.2s ease, opacity 0.2s ease;
}
.modal-enter-from, .modal-leave-to {
  opacity: 0;
}
.modal-enter-from .relative {
  transform: scale(0.95) translateY(10px);
  opacity: 0;
}
.modal-leave-to .relative {
  transform: scale(0.95) translateY(10px);
  opacity: 0;
}
</style>
