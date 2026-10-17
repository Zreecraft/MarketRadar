<template>
  <transition
    enter-active-class="transition ease-out duration-200"
    enter-from-class="opacity-0 -translate-y-1"
    enter-to-class="opacity-100 translate-y-0"
    leave-active-class="transition ease-in duration-150"
    leave-from-class="opacity-100 translate-y-0"
    leave-to-class="opacity-0 -translate-y-1"
  >
    <div
      v-if="!backendStatus.online"
      class="bg-amber-500 text-white text-sm font-medium px-4 py-2.5 flex flex-wrap items-center justify-center gap-x-3 gap-y-1 text-center"
      role="alert"
    >
      <svg class="w-4 h-4 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
      </svg>
      <span>Backend tidak terhubung — server mungkin sedang mati. Data tidak dapat dimuat sampai server kembali.</span>
      <button
        @click="retry"
        :disabled="checking"
        class="px-3 py-1 bg-white/20 hover:bg-white/30 text-white text-xs font-bold rounded-lg transition-colors disabled:opacity-60 disabled:cursor-not-allowed flex-shrink-0"
      >
        {{ checking ? 'Mengecek...' : 'Coba Lagi' }}
      </button>
    </div>
  </transition>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { backendStatus, checkBackend } from '../services/backendStatus'

const checking = ref(false)
let pollTimer = null

const retry = async () => {
  checking.value = true
  await checkBackend()
  checking.value = false
}

// Saat offline: ping /api/health tiap 15 detik supaya banner hilang sendiri saat server nyala
const startPolling = () => {
  if (!pollTimer) pollTimer = setInterval(() => { checkBackend() }, 15000)
}
const stopPolling = () => {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

watch(
  () => backendStatus.online,
  (online) => {
    if (online) stopPolling()
    else startPolling()
  }
)

onMounted(() => {
  if (!backendStatus.online) startPolling()
})
onUnmounted(stopPolling)
</script>
