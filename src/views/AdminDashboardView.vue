<template>
  <div class="min-h-screen flex bg-bg-main">

    <!-- Mobile Backdrop -->
    <div
      v-if="showMobileSidebar"
      @click="showMobileSidebar = false"
      class="fixed inset-0 bg-black/50 z-30 md:hidden"
    ></div>

    <!-- Sidebar -->
    <aside
      class="w-64 bg-primary text-white flex flex-col fixed h-full z-40 transition-transform duration-200 md:translate-x-0"
      :class="showMobileSidebar ? 'translate-x-0' : '-translate-x-full'"
    >
      <div class="p-5 border-b border-white/10">
        <router-link to="/" class="flex items-center gap-2.5">
          <img src="../assets/logo.svg" alt="MarketRadar" class="w-8 h-8 rounded-lg" />
          <div>
            <span class="font-bold text-lg tracking-tight">MarketRadar</span>
            <p class="text-[10px] text-accent-light uppercase tracking-widest font-semibold">Admin Panel</p>
          </div>
        </router-link>
      </div>

      <nav class="flex-1 p-3 space-y-1">
        <button
          v-for="item in sidebarItems"
          :key="item.id"
          @click="activeSection = item.id; showMobileSidebar = false"
          class="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200"
          :class="activeSection === item.id ? 'bg-accent text-white shadow-md shadow-accent/30' : 'text-white/60 hover:text-white hover:bg-white/5'"
        >
          <span v-html="item.icon" class="w-5 h-5 flex-shrink-0"></span>
          {{ item.label }}
        </button>
      </nav>

      <div class="p-3 border-t border-white/10 space-y-1">
        <a
          href="https://web.telegram.org/k/#@MarketRadarIDBot"
          target="_blank"
          rel="noopener noreferrer"
          class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-sky-300 hover:text-white hover:bg-white/5 transition-all duration-200"
        >
          <img src="../assets/logo.svg" alt="MarketRadar" class="w-5 h-5 rounded-full" />
          <svg class="w-5 h-5" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.64 6.8c-.15 1.58-.8 5.42-1.13 7.19-.14.75-.42 1-.68 1.03-.58.05-1.02-.38-1.58-.75-.88-.58-1.38-.94-2.23-1.5-.99-.65-.35-1.01.22-1.59.15-.15 2.71-2.48 2.76-2.69a.2.2 0 00-.05-.18c-.06-.05-.14-.03-.21-.02-.09.02-1.49.95-4.22 2.79-.4.27-.76.41-1.08.4-.36-.01-1.04-.2-1.55-.37-.63-.2-1.12-.31-1.08-.66.02-.18.27-.36.74-.55 2.92-1.27 4.86-2.11 5.83-2.51 2.78-1.16 3.35-1.36 3.73-1.36.08 0 .27.02.39.12.1.08.13.19.14.27-.01.06.01.24 0 .37z"/></svg>
          Bot Telegram
        </a>
        <router-link to="/" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-white/60 hover:text-white hover:bg-white/5 transition-all duration-200">
          <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 17l-5-5m0 0l5-5m-5 5h12" /></svg>
          Kembali ke App
        </router-link>
        <button @click="handleLogout" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-white/60 hover:text-red-400 hover:bg-red-500/10 transition-all duration-200">
          <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" /></svg>
          Keluar
        </button>
      </div>
    </aside>

    <!-- Main Content -->
    <main class="flex-1 md:ml-64 min-w-0">

      <!-- Header Bar -->
      <div class="bg-bg-card border-b border-border-light px-4 sm:px-8 py-4 flex items-center justify-between gap-3 sticky top-0 z-30">
        <div class="flex items-center gap-3 min-w-0">
          <button
            @click="showMobileSidebar = true"
            aria-label="Buka menu admin"
            class="md:hidden p-2 rounded-lg text-text-secondary hover:text-primary hover:bg-gray-100"
          >
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" /></svg>
          </button>
          <div class="min-w-0">
            <h1 class="text-base sm:text-lg font-bold text-primary truncate">{{ currentSection.title }}</h1>
            <p class="text-xs text-text-secondary truncate">{{ currentSection.description }}</p>
          </div>
        </div>
        <div class="flex items-center gap-3">
          <div class="flex items-center gap-2 px-3 py-1.5 bg-accent-lighter rounded-full">
            <span class="w-2 h-2 bg-accent rounded-full animate-pulse"></span>
            <span class="text-xs text-accent font-medium">System Online</span>
          </div>
          <div class="w-8 h-8 bg-primary rounded-full flex items-center justify-center text-white text-xs font-bold">
            {{ authStore.user?.name?.charAt(0)?.toUpperCase() || 'A' }}
          </div>
        </div>
      </div>

      <div class="p-8">

        <!-- Loading -->
        <div v-if="loading" class="space-y-6">
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div v-for="i in 4" :key="i" class="h-28 bg-bg-card rounded-xl border border-border-light animate-pulse"></div>
          </div>
          <div class="h-64 bg-bg-card rounded-xl border border-border-light animate-pulse"></div>
        </div>

        <!-- Section: Statistik Sistem -->
        <template v-else-if="activeSection === 'stats'">
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
            <div class="bg-bg-card rounded-xl border border-border-light p-5">
              <div class="flex items-center justify-between mb-3">
                <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Total User</p>
                <div class="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center">
                  <svg class="w-5 h-5 text-blue-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" /></svg>
                </div>
              </div>
              <p class="text-3xl font-bold text-primary">{{ stats.total_users }}</p>
              <p class="text-xs text-accent mt-1">terdaftar</p>
            </div>

            <div class="bg-bg-card rounded-xl border border-border-light p-5">
              <div class="flex items-center justify-between mb-3">
                <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Total Keyword</p>
                <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                  <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" /></svg>
                </div>
              </div>
              <p class="text-3xl font-bold text-primary">{{ stats.total_keywords }}</p>
              <p class="text-xs text-accent mt-1">dilacak</p>
            </div>

            <div class="bg-bg-card rounded-xl border border-border-light p-5">
              <div class="flex items-center justify-between mb-3">
                <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Total Produk</p>
                <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                  <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" /></svg>
                </div>
              </div>
              <p class="text-3xl font-bold text-primary">{{ stats.total_products.toLocaleString('id-ID') }}</p>
              <p class="text-xs text-accent mt-1">terkumpul</p>
            </div>

            <div class="bg-bg-card rounded-xl border border-border-light p-5">
              <div class="flex items-center justify-between mb-3">
                <p class="text-xs font-medium text-text-secondary uppercase tracking-wider">Total Review</p>
                <div class="w-10 h-10 bg-amber-50 rounded-lg flex items-center justify-center">
                  <svg class="w-5 h-5 text-amber-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" /></svg>
                </div>
              </div>
              <p class="text-3xl font-bold text-primary">{{ stats.total_reviews.toLocaleString('id-ID') }}</p>
              <p class="text-xs text-accent mt-1">ulasan</p>
            </div>
          </div>

          <!-- Sync All Section -->
          <div class="bg-bg-card rounded-xl border border-border-light p-6 mb-6">
            <div class="flex items-center justify-between">
              <div class="flex items-center gap-3">
                <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                  <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" /></svg>
                </div>
                <div>
                  <h3 class="text-sm font-bold text-primary">Sync Semua Data</h3>
                  <p class="text-xs text-text-secondary">Re-scrape ulang semua keyword yang di-tracked oleh semua user.</p>
                </div>
              </div>
              <button
                @click="syncAll"
                :disabled="syncingAll"
                class="inline-flex items-center gap-2 px-5 py-2.5 bg-accent hover:bg-accent-hover text-white text-sm font-semibold rounded-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-sm hover:shadow-md"
              >
                <svg v-if="!syncingAll" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" /></svg>
                <svg v-else class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path></svg>
                {{ syncingAll ? `Syncing... (${syncProgress})` : 'Sync Semua' }}
              </button>
            </div>
            <div v-if="syncResult" class="mt-3 p-3 rounded-lg text-sm" :class="syncResult.success ? 'bg-accent-lighter text-accent' : 'bg-red-50 text-red-600'">
              {{ syncResult.message }}
            </div>
          </div>

          <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <div class="bg-bg-card rounded-xl border border-border-light p-6">
              <div class="flex items-center gap-3 mb-4">
                <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                  <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4" /></svg>
                </div>
                <div>
                  <h3 class="text-sm font-bold text-primary">Database</h3>
                  <p class="text-xs text-text-secondary">marketradar.db</p>
                </div>
              </div>
              <div class="flex items-center gap-4">
                <div class="text-center">
                  <p class="text-2xl font-bold text-accent">{{ stats.db_size_mb }}</p>
                  <p class="text-xs text-text-muted">MB</p>
                </div>
                <div class="flex-1">
                  <div class="h-2.5 bg-gray-100 rounded-full overflow-hidden">
                    <div class="h-full bg-accent rounded-full transition-all duration-700" :style="{ width: Math.min(stats.db_size_mb * 10, 100) + '%' }"></div>
                  </div>
                </div>
              </div>
            </div>

            <div class="bg-bg-card rounded-xl border border-border-light p-6">
              <div class="flex items-center gap-3 mb-4">
                <div class="w-10 h-10 rounded-lg flex items-center justify-center" :class="stats.api_status === 'operational' ? 'bg-accent-lighter' : 'bg-red-50'">
                  <svg class="w-5 h-5" :class="stats.api_status === 'operational' ? 'text-accent' : 'text-red-500'" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 12h14M5 12a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v4a2 2 0 01-2 2M5 12a2 2 0 00-2 2v4a2 2 0 002 2h14a2 2 0 002-2v-4a2 2 0 00-2-2" /></svg>
                </div>
                <div>
                  <h3 class="text-sm font-bold text-primary">Scraper API</h3>
                  <p class="text-xs text-text-secondary">Apify Cloud Actor</p>
                </div>
              </div>
              <div class="flex items-center gap-2">
                <span class="px-3 py-1 rounded-full text-xs font-bold"
                  :class="stats.api_status === 'operational' ? 'bg-accent-lighter text-accent' : 'bg-red-50 text-red-600'">
                  {{ stats.api_status === 'operational' ? 'Operational' : 'Error' }}
                </span>
              </div>
            </div>
          </div>
        </template>

        <!-- Section: Manajemen User -->
        <template v-else-if="activeSection === 'users'">
          <div class="bg-bg-card rounded-xl border border-border-light overflow-hidden">
            <div class="p-6 border-b border-border-light">
              <div class="flex items-center justify-between">
                <div>
                  <h3 class="text-lg font-bold text-primary">Semua User</h3>
                  <p class="text-sm text-text-secondary">{{ users.length }} user terdaftar</p>
                </div>
              </div>
            </div>
            <div class="overflow-x-auto">
              <table class="hidden md:table w-full">
                <thead class="bg-[#F8F9FA]">
                  <tr>
                    <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">User</th>
                    <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Role</th>
                    <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Pencarian</th>
                    <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Terakhir Aktif</th>
                    <th class="text-left text-xs font-semibold text-text-secondary uppercase tracking-wider px-6 py-4">Terdaftar</th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-border-light">
                  <tr v-for="u in users" :key="u.id" class="hover:bg-[#F8F9FA] transition-colors">
                    <td class="px-6 py-4">
                      <div class="flex items-center gap-3">
                        <div class="w-9 h-9 rounded-full flex items-center justify-center text-white text-sm font-bold"
                          :class="u.role === 'admin' ? 'bg-accent' : 'bg-primary'">
                          {{ u.name.charAt(0).toUpperCase() }}
                        </div>
                        <div>
                          <p class="text-sm font-medium text-primary">{{ u.name }}</p>
                          <p class="text-xs text-text-muted">{{ u.email }}</p>
                        </div>
                      </div>
                    </td>
                    <td class="px-6 py-4">
                      <span class="px-2.5 py-1 rounded-full text-[10px] font-bold uppercase"
                        :class="u.role === 'admin' ? 'bg-accent-lighter text-accent' : 'bg-gray-100 text-gray-600'">
                        {{ u.role }}
                      </span>
                    </td>
                    <td class="px-6 py-4">
                      <span class="text-sm font-medium text-primary">{{ u.search_count }}</span>
                    </td>
                    <td class="px-6 py-4">
                      <span class="text-sm text-text-secondary">{{ formatRelative(u.last_active_at) }}</span>
                    </td>
                    <td class="px-6 py-4">
                      <span class="text-sm text-text-secondary">{{ formatDate(u.created_at) }}</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <!-- Mobile: kartu user (HP) - tanpa scroll horizontal -->
            <div class="md:hidden divide-y divide-border-light">
              <div v-for="u in users" :key="'m-' + u.id" class="p-4 flex items-center gap-3">
                <div class="w-10 h-10 rounded-full flex items-center justify-center text-white text-sm font-bold flex-shrink-0"
                  :class="u.role === 'admin' ? 'bg-accent' : 'bg-primary'">
                  {{ u.name.charAt(0).toUpperCase() }}
                </div>
                <div class="flex-1 min-w-0">
                  <div class="flex items-center gap-2">
                    <p class="text-sm font-medium text-primary truncate">{{ u.name }}</p>
                    <span class="px-1.5 py-0.5 rounded text-[9px] font-bold uppercase flex-shrink-0"
                      :class="u.role === 'admin' ? 'bg-accent-lighter text-accent' : 'bg-gray-100 text-gray-500'">
                      {{ u.role }}
                    </span>
                  </div>
                  <p class="text-xs text-text-muted truncate">{{ u.email }}</p>
                </div>
                <div class="text-right flex-shrink-0">
                  <p class="text-sm font-semibold text-primary">{{ u.search_count }} pencarian</p>
                  <p class="text-[10px] text-text-muted">{{ formatRelative(u.last_active_at) }}</p>
                </div>
              </div>
            </div>
          </div>
        </template>

        <!-- Section: Log Aktivitas -->
        <template v-else-if="activeSection === 'activity'">
          <div class="bg-bg-card rounded-xl border border-border-light p-6 mb-6">
            <div class="flex items-center gap-3 mb-4">
              <div class="w-10 h-10 bg-amber-50 rounded-lg flex items-center justify-center">
                <svg class="w-5 h-5 text-amber-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" /></svg>
              </div>
              <div>
                <h3 class="text-sm font-bold text-primary">Laporan Error dari User</h3>
                <p class="text-xs text-text-secondary">Laporan via tombol "Lapor" di dashboard user</p>
              </div>
            </div>
            <div class="bg-amber-50 border border-amber-200 rounded-xl p-6 text-center">
              <svg class="w-10 h-10 mx-auto mb-3 text-amber-400" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" /></svg>
              <p class="text-sm text-amber-700 font-medium">Belum ada laporan error</p>
              <p class="text-xs text-amber-600 mt-1">Laporan dari user akan muncul di sini secara real-time.</p>
            </div>
          </div>

          <div class="bg-bg-card rounded-xl border border-border-light p-6">
            <div class="flex items-center gap-3 mb-5">
              <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
              </div>
              <div>
                <h3 class="text-sm font-bold text-primary">Log Aktivitas User</h3>
                <p class="text-xs text-text-secondary">Riwayat pencarian semua user</p>
              </div>
            </div>
            <div class="space-y-2">
              <div v-for="u in users" :key="u.id" class="flex items-center gap-3 p-4 bg-bg-main rounded-xl border border-border-light hover:border-accent/30 transition-colors">
                <div class="w-10 h-10 rounded-full flex items-center justify-center text-white text-sm font-bold flex-shrink-0"
                  :class="u.role === 'admin' ? 'bg-accent' : 'bg-primary'">
                  {{ u.name.charAt(0).toUpperCase() }}
                </div>
                <div class="flex-1 min-w-0">
                  <div class="flex items-center gap-2">
                    <p class="text-sm font-medium text-primary truncate">{{ u.name }}</p>
                    <span class="px-1.5 py-0.5 rounded text-[9px] font-bold uppercase flex-shrink-0"
                      :class="u.role === 'admin' ? 'bg-accent-lighter text-accent' : 'bg-gray-100 text-gray-500'">
                      {{ u.role }}
                    </span>
                  </div>
                  <p class="text-xs text-text-muted truncate">{{ u.email }}</p>
                </div>
                <div class="text-right flex-shrink-0">
                  <p class="text-sm font-semibold text-primary">{{ u.search_count }}</p>
                  <p class="text-[10px] text-text-muted">{{ formatRelative(u.last_active_at) }}</p>
                </div>
              </div>
              <div v-if="users.length === 0" class="text-center py-12">
                <svg class="w-12 h-12 mx-auto text-text-muted mb-3" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" /></svg>
                <p class="text-sm text-text-muted">Belum ada user aktif.</p>
              </div>
            </div>
          </div>
        </template>

        <!-- Section: Kesehatan Sistem -->
        <template v-else-if="activeSection === 'health'">
          <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div class="bg-bg-card rounded-xl border border-border-light p-6">
              <div class="flex items-center gap-3 mb-4">
                <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                  <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 12h14M5 12a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v4a2 2 0 01-2 2M5 12a2 2 0 00-2 2v4a2 2 0 002 2h14a2 2 0 002-2v-4a2 2 0 00-2-2" /></svg>
                </div>
                <div>
                  <p class="text-sm font-bold text-primary">Backend API</p>
                  <p class="text-xs text-accent">Operational</p>
                </div>
              </div>
              <p class="text-xs text-text-muted">FastAPI + SQLite + Uvicorn</p>
            </div>

            <div class="bg-bg-card rounded-xl border border-border-light p-6">
              <div class="flex items-center gap-3 mb-4">
                <div class="w-10 h-10 rounded-lg flex items-center justify-center"
                  :class="stats.api_status === 'operational' ? 'bg-accent-lighter' : 'bg-red-50'">
                  <svg class="w-5 h-5" :class="stats.api_status === 'operational' ? 'text-accent' : 'text-red-500'" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 12h14M5 12a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v4a2 2 0 01-2 2M5 12a2 2 0 00-2 2v4a2 2 0 002 2h14a2 2 0 002-2v-4a2 2 0 00-2-2" /></svg>
                </div>
                <div>
                  <p class="text-sm font-bold text-primary">Scraper (Apify)</p>
                  <p :class="stats.api_status === 'operational' ? 'text-xs text-accent' : 'text-xs text-red-600'">{{ stats.api_status === 'operational' ? 'Operational' : 'Error' }}</p>
                </div>
              </div>
              <p class="text-xs text-text-muted">Tokopedia Search + Review Actor</p>
            </div>

            <div class="bg-bg-card rounded-xl border border-border-light p-6">
              <div class="flex items-center gap-3 mb-4">
                <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                  <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4" /></svg>
                </div>
                <div>
                  <p class="text-sm font-bold text-primary">Database</p>
                  <p class="text-xs text-accent">Operational</p>
                </div>
              </div>
              <p class="text-xs text-text-muted">SQLite {{ stats.db_size_mb }} MB</p>
            </div>
          </div>

          <div class="bg-bg-card rounded-xl border border-border-light p-6">
            <div class="flex items-center gap-3 mb-5">
              <div class="w-10 h-10 bg-accent-lighter rounded-lg flex items-center justify-center">
                <svg class="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
              </div>
              <div>
                <h3 class="text-sm font-bold text-primary">Info Sistem</h3>
                <p class="text-xs text-text-secondary">Detail komponen infrastruktur</p>
              </div>
            </div>
            <div class="grid grid-cols-2 md:grid-cols-4 gap-3">
              <div class="p-4 bg-bg-main rounded-xl border border-border-light">
                <p class="text-[10px] text-text-muted uppercase tracking-wider mb-1">Framework</p>
                <p class="text-sm font-bold text-primary">FastAPI 0.115</p>
              </div>
              <div class="p-4 bg-bg-main rounded-xl border border-border-light">
                <p class="text-[10px] text-text-muted uppercase tracking-wider mb-1">Frontend</p>
                <p class="text-sm font-bold text-primary">Vue 3.5 + Vite</p>
              </div>
              <div class="p-4 bg-bg-main rounded-xl border border-border-light">
                <p class="text-[10px] text-text-muted uppercase tracking-wider mb-1">Database</p>
                <p class="text-sm font-bold text-primary">SQLite</p>
              </div>
              <div class="p-4 bg-bg-main rounded-xl border border-border-light">
                <p class="text-[10px] text-text-muted uppercase tracking-wider mb-1">Scraper</p>
                <p class="text-sm font-bold text-primary">Apify Cloud</p>
              </div>
            </div>
          </div>
        </template>

      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import api from '../services/api'

const router = useRouter()
const authStore = useAuthStore()

const loading = ref(true)
const showMobileSidebar = ref(false)
const activeSection = ref('stats')
const stats = ref({ total_users: 0, total_keywords: 0, total_products: 0, total_reviews: 0, db_size_mb: 0, api_status: 'unknown' })
const users = ref([])
const syncingAll = ref(false)
const syncProgress = ref('')
const syncResult = ref(null)

const sidebarItems = [
  {
    id: 'stats',
    label: 'Statistik Sistem',
    icon: '<svg fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" /></svg>',
  },
  {
    id: 'users',
    label: 'Manajemen User',
    icon: '<svg fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" /></svg>',
  },
  {
    id: 'activity',
    label: 'Log Aktivitas',
    icon: '<svg fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>',
  },
  {
    id: 'health',
    label: 'Kesehatan Sistem',
    icon: '<svg fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" /></svg>',
  },
]

const currentSection = computed(() => {
  const map = {
    stats: { title: 'Statistik Sistem', description: 'Ringkasan data dan metrik MarketRadar secara keseluruhan.' },
    users: { title: 'Manajemen User', description: 'Daftar semua user yang terdaftar di sistem.' },
    activity: { title: 'Log Aktivitas', description: 'Riwayat aktivitas dan laporan error dari user.' },
    health: { title: 'Kesehatan Sistem', description: 'Status komponen infrastruktur MarketRadar.' },
  }
  return map[activeSection.value] || map.stats
})

const formatRelative = (ts) => {
  if (!ts) return 'Belum pernah'
  try {
    const date = new Date(ts)
    const now = new Date()
    const diff = Math.floor((now - date) / 1000)
    if (diff < 60) return 'Baru saja'
    if (diff < 3600) return Math.floor(diff / 60) + ' menit lalu'
    if (diff < 86400) return Math.floor(diff / 3600) + ' jam lalu'
    return Math.floor(diff / 86400) + ' hari lalu'
  } catch { return '-' }
}

const formatDate = (ts) => {
  if (!ts) return '-'
  try {
    return new Date(ts).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' })
  } catch { return '-' }
}

const handleLogout = () => {
  authStore.logout()
  router.push('/login')
}

const syncAll = async () => {
  syncingAll.value = true
  syncResult.value = null
  syncProgress.value = '0/0'
  try {
    const historyRes = await api.get('/history')
    const searches = historyRes.data
    let synced = 0
    let failed = 0
    for (const s of searches) {
      syncProgress.value = `${synced + 1}/${searches.length}`
      try {
        await api.post(`/search/${s.id}/sync`, { marketplace: 'all' })
        synced++
      } catch (e) {
        console.error(`Sync failed for ${s.keyword}:`, e)
        failed++
      }
    }
    syncResult.value = {
      success: true,
      message: `Sync selesai: ${synced} berhasil, ${failed} gagal dari ${searches.length} keyword.`
    }
    await fetchData()
  } catch (e) {
    syncResult.value = { success: false, message: 'Gagal mengambil data riwayat.' }
  } finally {
    syncingAll.value = false
  }
}

const fetchData = async () => {
  loading.value = true
  try {
    const [statsRes, usersRes] = await Promise.all([
      api.get('/admin/stats'),
      api.get('/admin/users'),
    ])
    stats.value = statsRes.data
    users.value = usersRes.data
  } catch (e) {
    console.error('Admin fetch error:', e)
    if (e.response?.status === 403) {
      router.push('/')
    }
  } finally {
    loading.value = false
  }
}

onMounted(fetchData)
</script>
