<template>
  <BackendStatusBanner />
  <router-view />
  <GlobalSyncBanner />
</template>

<script setup>
import BackendStatusBanner from './components/BackendStatusBanner.vue'
import GlobalSyncBanner from './components/GlobalSyncBanner.vue'
</script>
