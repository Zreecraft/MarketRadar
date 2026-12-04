<template>
  <header class="bg-bg-card border-b border-border-color sticky top-0 z-50">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex justify-between items-center h-16">
        <router-link to="/" class="flex items-center gap-2.5">
          <img src="../../assets/logo.svg" alt="MarketRadar" class="w-9 h-9 rounded-xl" />
          <span class="text-primary font-bold text-xl tracking-tight">MarketRadar</span>
        </router-link>

        <nav class="hidden md:flex items-center gap-1">
          <router-link
            v-for="item in navItems"
            :key="item.path"
            :to="item.path"
            class="px-4 py-2 text-sm font-medium rounded-lg transition-colors"
            :class="isActive(item.path) 
              ? 'bg-accent text-white' 
              : 'text-text-secondary hover:text-primary hover:bg-gray-50'"
          >
            {{ item.label }}
          </router-link>
        </nav>

        <div class="flex items-center gap-3">
          <div class="relative hidden sm:block">
            <button
              @click="showTelegramMenu = !showTelegramMenu; showUserMenu = false"
              title="Buka Bot Telegram @MarketRadarIDBot"
              class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold text-sky-700 bg-sky-50 hover:bg-sky-100 border border-sky-200 transition-colors"
            >
              <img src="../../assets/logo.svg" alt="MarketRadar" class="w-4 h-4 rounded-full" />
              <svg class="w-4 h-4" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.64 6.8c-.15 1.58-.8 5.42-1.13 7.19-.14.75-.42 1-.68 1.03-.58.05-1.02-.38-1.58-.75-.88-.58-1.38-.94-2.23-1.5-.99-.65-.35-1.01.22-1.59.15-.15 2.71-2.48 2.76-2.69a.2.2 0 00-.05-.18c-.06-.05-.14-.03-.21-.02-.09.02-1.49.95-4.22 2.79-.4.27-.76.41-1.08.4-.36-.01-1.04-.2-1.55-.37-.63-.2-1.12-.31-1.08-.66.02-.18.27-.36.74-.55 2.92-1.27 4.86-2.11 5.83-2.51 2.78-1.16 3.35-1.36 3.73-1.36.08 0 .27.02.39.12.1.08.13.19.14.27-.01.06.01.24 0 .37z"/>
              </svg>
              Bot Telegram
            </button>

            <div
              v-if="showTelegramMenu"
              class="absolute right-0 mt-2 w-60 bg-bg-card rounded-xl shadow-elevated border border-border-color py-1.5 z-50"
            >
              <div class="px-3.5 py-2 border-b border-border-light">
                <div class="flex items-center gap-2">
                  <img src="../../assets/logo.svg" alt="MarketRadar" class="w-5 h-5 rounded-full" />
                  <p class="text-xs font-bold text-primary">@MarketRadarIDBot</p>
                </div>
                <p class="text-[11px] text-text-secondary mt-1">Ketik <code class="bg-gray-100 px-1 rounded">/cari &lt;keyword&gt;</code> di chat</p>
              </div>
              <a
                href="https://web.telegram.org/k/#@MarketRadarIDBot"
                target="_blank"
                rel="noopener noreferrer"
                @click="showTelegramMenu = false"
                class="block px-3.5 py-2 text-xs font-medium text-sky-700 hover:bg-sky-50"
              >
                Buka di Telegram Web (Browser)
              </a>
              <a
                href="https://t.me/MarketRadarIDBot"
                target="_blank"
                rel="noopener noreferrer"
                @click="showTelegramMenu = false"
                class="block px-3.5 py-2 text-xs font-medium text-text-secondary hover:bg-gray-50"
              >
                Buka di Aplikasi Telegram (HP/PC)
              </a>
            </div>
          </div>

          <button
            @click="toggleMobileMenu"
            aria-label="Buka menu navigasi"
            class="md:hidden flex items-center justify-center min-w-[40px] min-h-[40px] p-2.5 text-text-secondary hover:text-primary rounded-lg hover:bg-gray-50"
          >
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </button>

          <div class="relative">
            <button
              @click="showUserMenu = !showUserMenu"
              aria-label="Menu pengguna"
              class="w-10 h-10 bg-primary rounded-full flex items-center justify-center text-white hover:bg-primary-light transition-colors"
            >
              <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
              </svg>
            </button>

            <transition
              enter-active-class="transition ease-out duration-100"
              enter-from-class="transform opacity-0 scale-95"
              enter-to-class="transform opacity-100 scale-100"
              leave-active-class="transition ease-in duration-75"
              leave-from-class="transform opacity-100 scale-100"
              leave-to-class="transform opacity-0 scale-95"
            >
              <div
                v-if="showUserMenu"
                class="absolute right-0 mt-2 w-48 bg-bg-card rounded-xl shadow-elevated border border-border-color py-1 z-50"
              >
                <div class="px-4 py-2 border-b border-border-light">
                  <div class="flex items-center gap-2">
                    <p class="text-sm font-medium text-primary">{{ displayName }}</p>
                    <span v-if="authStore.isAdmin" class="px-1.5 py-0.5 bg-amber-100 text-amber-700 text-[10px] font-bold rounded uppercase">Admin</span>
                  </div>
                  <p class="text-xs text-text-secondary">{{ displayEmail }}</p>
                </div>
                <router-link v-if="authStore.isAdmin" to="/admin-dashboard" @click="showUserMenu = false" class="w-full text-left px-4 py-2.5 min-h-10 text-sm text-amber-600 hover:bg-amber-50 flex items-center gap-2">
                  <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" /></svg>
                  Admin Panel
                </router-link>
                <button
                  @click="handleLogout"
                  class="w-full text-left px-4 py-2.5 min-h-10 text-sm text-danger hover:bg-red-50 flex items-center gap-2"
                >
                  <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                  </svg>
                  Keluar
                </button>
              </div>
            </transition>
          </div>
        </div>
      </div>
    </div>

    <transition
      enter-active-class="transition ease-out duration-200"
      enter-from-class="opacity-0 -translate-y-1"
      enter-to-class="opacity-100 translate-y-0"
      leave-active-class="transition ease-in duration-150"
      leave-from-class="opacity-100 translate-y-0"
      leave-to-class="opacity-0 -translate-y-1"
    >
      <div v-if="showMobileMenu" class="md:hidden bg-bg-card border-b border-border-color">
        <div class="px-4 py-3 space-y-1">
          <router-link
            v-for="item in navItems"
            :key="item.path"
            :to="item.path"
            @click="showMobileMenu = false"
            class="block px-4 py-2.5 min-h-10 text-sm font-medium rounded-lg transition-colors"
            :class="isActive(item.path) 
              ? 'bg-accent text-white' 
              : 'text-text-secondary hover:text-primary hover:bg-gray-50'"
          >
            {{ item.label }}
          </router-link>
          <a
            href="https://web.telegram.org/a/#@MarketRadarIDBot"
            target="_blank"
            rel="noopener noreferrer"
            @click="showMobileMenu = false"
            class="flex items-center gap-2 px-4 py-2.5 min-h-10 text-sm font-semibold rounded-lg text-sky-700 bg-sky-50 hover:bg-sky-100"
          >
            <img src="../../assets/logo.svg" alt="MarketRadar" class="w-4 h-4 rounded-full" />
            Telegram Web (@MarketRadarIDBot)
          </a>
          <a
            href="https://t.me/MarketRadarIDBot"
            target="_blank"
            rel="noopener noreferrer"
            @click="showMobileMenu = false"
            class="flex items-center gap-2 px-4 py-2 min-h-10 text-xs font-medium rounded-lg text-text-secondary hover:bg-gray-50"
          >
            <img src="../../assets/logo.svg" alt="MarketRadar" class="w-4 h-4 rounded-full" />
            Aplikasi Telegram (HP/PC)
          </a>
        </div>
      </div>
    </transition>
  </header>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const showUserMenu = ref(false)
const showTelegramMenu = ref(false)
const showMobileMenu = ref(false)

const displayName = computed(() => authStore.user?.name || 'MarketRadar User')
const displayEmail = computed(() => authStore.user?.email || '')

const navItems = computed(() => {
  const items = [
    { path: '/', label: 'Beranda' },
    { path: '/history', label: 'Arsip & Pusat Data' },
    { path: '/reports', label: 'Laporan Excel' },
  ]
  return items
})

const isActive = (path) => {
  if (path === '/') return route.path === '/'
  if (path === '/history') return route.path === '/history'
  return route.path.startsWith(path)
}

const toggleMobileMenu = () => {
  showMobileMenu.value = !showMobileMenu.value
}

const handleLogout = () => {
  authStore.logout()
  showUserMenu.value = false
  router.push('/login')
}

const closeMenus = (e) => {
  if (!e.target.closest('.relative')) {
    showUserMenu.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', closeMenus)
})

onUnmounted(() => {
  document.removeEventListener('click', closeMenus)
})
</script>
