<template>
  <Transition name="sync-slide">
    <div
      v-if="notice"
      class="fixed bottom-5 right-5 z-50 max-w-sm w-[calc(100vw-2.5rem)] rounded-xl shadow-lg border px-4 py-3 flex items-start gap-3 backdrop-blur-sm"
      :class="bannerClass"
      role="status"
      aria-live="polite"
    >
      <div class="mt-0.5 shrink-0">
        <svg
          v-if="notice.type === 'running'"
          class="w-5 h-5 animate-spin text-teal-600"
          fill="none"
          viewBox="0 0 24 24"
        >
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" />
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
        </svg>
        <svg
          v-else-if="notice.type === 'success'"
          class="w-5 h-5 text-emerald-600"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
        >
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
        </svg>
        <svg
          v-else
          class="w-5 h-5 text-red-600"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
        >
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      </div>

      <div class="flex-1 min-w-0">
        <p class="text-sm font-semibold leading-snug">{{ titleText }}</p>
        <p class="text-xs mt-0.5 opacity-90 break-words">{{ notice.message }}</p>
      </div>

      <button
        v-if="notice.type !== 'running'"
        @click="searchStore.clearSyncNotice()"
        class="shrink-0 p-1 rounded-lg hover:bg-black/5 transition-colors"
        aria-label="Tutup notifikasi sync"
      >
        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </div>
  </Transition>
</template>

<script setup>
import { computed } from 'vue'
import { useSearchStore } from '../stores/search'

const searchStore = useSearchStore()
const notice = computed(() => searchStore.syncNotice)

const titleText = computed(() => {
  if (!notice.value) return ''
  if (notice.value.type === 'running') return 'Sinkronisasi Berjalan'
  if (notice.value.type === 'success') return 'Sinkronisasi Selesai'
  return 'Sinkronisasi Gagal'
})

const bannerClass = computed(() => {
  if (!notice.value) return ''
  if (notice.value.type === 'running') {
    return 'bg-teal-50/95 border-teal-200 text-teal-900'
  }
  if (notice.value.type === 'success') {
    return 'bg-emerald-50/95 border-emerald-200 text-emerald-900'
  }
  return 'bg-red-50/95 border-red-200 text-red-900'
})
</script>

<style scoped>
.sync-slide-enter-active,
.sync-slide-leave-active {
  transition: all 0.22s ease;
}
.sync-slide-enter-from,
.sync-slide-leave-to {
  opacity: 0;
  transform: translateY(12px);
}
</style>
