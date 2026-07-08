<script setup>
import { useRouter } from "vue-router";
import { Home, Search, AlertTriangle } from "@lucide/vue";

const router = useRouter();
</script>

<template>
  <div
    class="min-h-screen bg-gray-50 dark:bg-gray-950 flex items-center justify-center px-4"
  >
    <div class="text-center space-y-8 animate-scale-in">
      <!-- 404 Text -->
      <div class="relative">
        <p
          class="text-9xl font-black text-gray-100 dark:text-gray-800 select-none"
        >
          404
        </p>
        <div class="absolute inset-0 flex items-center justify-center">
          <div
            class="w-20 h-20 rounded-3xl bg-gradient-to-br from-primary-500 to-orange-600 flex items-center justify-center shadow-glow animate-float"
          >
            <AlertTriangle :size="36" class="text-white" />
          </div>
        </div>
      </div>

      <div class="space-y-3">
        <h1 class="text-3xl font-black text-gray-900 dark:text-white">
          Halaman Tidak Ditemukan
        </h1>
        <p class="text-gray-500 dark:text-gray-400 max-w-sm mx-auto">
          Halaman yang kamu cari tidak ada atau URL sudah tidak berlaku.
        </p>
      </div>

      <div class="flex gap-3 justify-center">
        <button
          @click="router.push('/')"
          class="btn-primary flex items-center gap-2"
        >
          <Home :size="16" /> Beranda
        </button>
        <button
          @click="router.push('/search')"
          class="btn-outline flex items-center gap-2"
        >
          <Search :size="16" /> Cari User
        </button>
      </div>
    </div>
  </div>
</template>
