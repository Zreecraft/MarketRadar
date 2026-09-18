<template>
  <div class="space-y-3">
    <div v-for="i in rows" :key="i" class="animate-pulse" :class="type === 'card' ? '' : 'flex items-center gap-4'">
      <div v-if="type === 'table'" class="flex items-center gap-4 w-full">
        <div class="w-12 h-12 bg-gray-200 rounded-lg flex-shrink-0"></div>
        <div class="flex-1 space-y-2">
          <div class="h-4 bg-gray-200 rounded w-3/4"></div>
          <div class="h-3 bg-gray-100 rounded w-1/2"></div>
        </div>
        <div class="h-4 bg-gray-200 rounded w-16"></div>
        <div class="h-4 bg-gray-200 rounded w-20"></div>
        <div class="h-4 bg-gray-200 rounded w-12"></div>
        <div class="h-6 bg-gray-200 rounded-full w-16"></div>
      </div>
      <div v-else-if="type === 'card'" class="p-5 bg-bg-card rounded-xl border border-border-light">
        <div class="flex items-center justify-between mb-3">
          <div class="h-3 bg-gray-200 rounded w-24"></div>
          <div class="w-10 h-10 bg-gray-200 rounded-lg"></div>
        </div>
        <div class="h-8 bg-gray-200 rounded w-20 mb-2"></div>
        <div class="h-3 bg-gray-100 rounded w-16"></div>
      </div>
      <div v-else class="w-full">
        <div class="h-4 bg-gray-200 rounded w-full mb-2"></div>
        <div class="h-4 bg-gray-200 rounded w-5/6 mb-2"></div>
        <div class="h-4 bg-gray-200 rounded w-4/6"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  rows: { type: Number, default: 5 },
  type: { type: String, default: 'table' },
})
</script>
