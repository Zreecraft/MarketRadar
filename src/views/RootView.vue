<template>
  <HomeView v-if="isLogged" />
  <LandingView v-else />
</template>

<script setup>
import { computed } from 'vue'
import { useAuthStore } from '../stores/auth'
import HomeView from './HomeView.vue'
import LandingView from './LandingView.vue'

const authStore = useAuthStore()

// Public landing page for guests, app home for logged-in users — same URL (/).
const isLogged = computed(
  () => authStore.isAuthenticated || localStorage.getItem('isLoggedIn') === 'true'
)
</script>
