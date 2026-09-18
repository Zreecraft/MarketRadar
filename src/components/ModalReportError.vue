<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="show" class="fixed inset-0 z-50 flex items-center justify-center p-4" @click.self="$emit('close')">
        <div class="fixed inset-0 bg-black/50 backdrop-blur-sm transition-opacity"></div>
        <div class="relative bg-white rounded-2xl shadow-2xl w-full max-w-md z-10 transform transition-all">
          <div class="flex items-center justify-between px-6 py-4 border-b border-gray-100">
            <h3 class="text-lg font-bold text-gray-900">Laporkan Masalah</h3>
            <button @click="$emit('close')" class="w-8 h-8 flex items-center justify-center rounded-lg hover:bg-gray-100 transition-colors">
              <svg class="w-5 h-5 text-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
            </button>
          </div>

          <div class="p-6">
            <div v-if="submitted" class="text-center py-8">
              <div class="w-16 h-16 mx-auto mb-4 bg-green-100 rounded-full flex items-center justify-center">
                <svg class="w-8 h-8 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" /></svg>
              </div>
              <h4 class="text-lg font-bold text-gray-900 mb-2">Laporan Terkirim!</h4>
              <p class="text-sm text-gray-500">Terima kasih. Tim kami akan meninjau laporan Anda.</p>
            </div>

            <form v-else @submit.prevent="handleSubmit">
              <div class="mb-4">
                <label class="block text-sm font-medium text-gray-700 mb-1.5">Produk</label>
                <p class="text-sm text-gray-500 bg-gray-50 px-3 py-2 rounded-lg truncate">{{ productName || 'Produk #' + productId }}</p>
              </div>

              <div class="mb-4">
                <label class="block text-sm font-medium text-gray-700 mb-1.5">Kategori Masalah *</label>
                <select v-model="errorType" required class="w-full px-3 py-2.5 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-teal-500 focus:border-teal-500 outline-none transition-all bg-white">
                  <option value="" disabled>Pilih kategori masalah</option>
                  <option value="Scraping Error">Scraping Error - Data tidak terambil</option>
                  <option value="Data Fake">Data Fake - Data tidak akurat</option>
                  <option value="Harga Berubah">Harga Berubah - Harga tidak sesuai</option>
                </select>
              </div>

              <div class="mb-6">
                <label class="block text-sm font-medium text-gray-700 mb-1.5">Detail Masalah *</label>
                <textarea v-model="details" required rows="4" placeholder="Jelaskan masalah yang Anda temukan..." class="w-full px-3 py-2.5 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-teal-500 focus:border-teal-500 outline-none transition-all resize-none"></textarea>
              </div>

              <div v-if="errorMsg" class="mb-4 p-3 bg-red-50 border border-red-200 rounded-xl">
                <p class="text-sm text-red-600">{{ errorMsg }}</p>
              </div>

              <div class="flex items-center gap-3">
                <button type="button" @click="$emit('close')" class="flex-1 px-4 py-2.5 text-sm font-medium text-gray-600 bg-gray-100 hover:bg-gray-200 rounded-xl transition-colors">
                  Batal
                </button>
                <button type="submit" :disabled="submitting || !errorType || !details" class="flex-1 px-4 py-2.5 text-sm font-semibold text-white bg-red-500 hover:bg-red-600 rounded-xl transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2">
                  <svg v-if="submitting" class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path></svg>
                  {{ submitting ? 'Mengirim...' : 'Kirim Laporan' }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref } from 'vue'
import { useSearchStore } from '../stores/search'

const props = defineProps({
  show: Boolean,
  productId: [Number, String],
  productName: String,
})

const emit = defineEmits(['close', 'success'])

const searchStore = useSearchStore()
const errorType = ref('')
const details = ref('')
const submitting = ref(false)
const submitted = ref(false)
const errorMsg = ref('')

const handleSubmit = async () => {
  if (!errorType.value || !details.value) return
  submitting.value = true
  errorMsg.value = ''
  try {
    const fullDetails = `Produk: ${props.productName || props.productId}\n\n${details.value}`
    await searchStore.submitReport(errorType.value, fullDetails)
    submitted.value = true
    emit('success')
    setTimeout(() => {
      submitted.value = false
      errorType.value = ''
      details.value = ''
      emit('close')
    }, 2000)
  } catch (e) {
    errorMsg.value = 'Gagal mengirim laporan. Coba lagi.'
  } finally {
    submitting.value = false
  }
}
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
