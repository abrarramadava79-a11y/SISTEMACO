<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { Search, AlertCircle, Sparkles, ArrowRight, Clock } from "@lucide/vue";
import { useToastStore } from "../stores/useUIStore";
import { createRipple } from "../utils/helpers";

const router = useRouter();
const toast = useToastStore();

const userId = ref("");
const loading = ref(false);
const error = ref("");

const recent = ref(JSON.parse(localStorage.getItem("recentSearches") || "[]"));

async function handleSearch() {
  const id = parseInt(userId.value);
  if (!id || id < 1 || id > 20624) {
    error.value = "Masukkan User ID yang valid (1 – 20.624)";
    return;
  }
  error.value = "";
  loading.value = true;

  // Simpan ke recent searches
  const updated = [id, ...recent.value.filter((r) => r !== id)].slice(0, 5);
  recent.value = updated;
  localStorage.setItem("recentSearches", JSON.stringify(updated));

  await new Promise((r) => setTimeout(r, 300));
  loading.value = false;
  router.push(`/recommendations/${id}`);
}

function useRecent(id) {
  userId.value = String(id);
  handleSearch();
}
</script>

<template>
  <div
    class="min-h-screen bg-gradient-to-b from-orange-50 to-white dark:from-gray-900 dark:to-gray-950 flex items-center"
  >
    <div class="container-main px-4 py-20">
      <div class="max-w-lg mx-auto text-center space-y-8">
        <!-- Icon -->
        <div
          class="w-20 h-20 rounded-3xl bg-gradient-to-br from-primary-500 to-orange-600 flex items-center justify-center mx-auto shadow-glow animate-float"
        >
          <Search :size="32" class="text-white" />
        </div>

        <!-- Title -->
        <div>
          <h1 class="text-4xl font-black text-gray-900 dark:text-white mb-3">
            Cari <span class="text-primary-500">Rekomendasi</span>
          </h1>
          <p class="text-gray-500 dark:text-gray-400">
            Masukkan User ID untuk melihat Top-20 produk yang direkomendasikan
            secara personal.
          </p>
        </div>

        <!-- Search Form -->
        <div class="card p-6 space-y-4 text-left">
          <label
            class="block text-sm font-semibold text-gray-700 dark:text-gray-300"
          >
            User ID
          </label>

          <div class="flex gap-3">
            <div class="relative flex-1">
              <Search
                :size="18"
                class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
              />
              <input
                v-model="userId"
                type="number"
                placeholder="Contoh: 1, 42, 100..."
                class="input pl-10 h-12 text-base"
                :class="error ? 'border-red-400 focus:ring-red-400' : ''"
                min="1"
                max="20624"
                @keyup.enter="handleSearch"
                @input="error = ''"
                autofocus
              />
            </div>
            <button
              @click="handleSearch"
              @mousedown="createRipple"
              :disabled="loading"
              class="btn-primary h-12 px-6 disabled:opacity-70"
            >
              <span
                v-if="loading"
                class="animate-spin w-4 h-4 border-2 border-white border-t-transparent rounded-full"
              />
              <span v-else class="flex items-center gap-1.5"
                >Lihat <ArrowRight :size="16"
              /></span>
            </button>
          </div>

          <!-- Error -->
          <Transition name="fade">
            <div
              v-if="error"
              class="flex items-center gap-2 text-red-600 dark:text-red-400 text-sm"
            >
              <AlertCircle :size="14" />
              {{ error }}
            </div>
          </Transition>

          <p class="text-xs text-gray-400">Range User ID: 1 – 20.624</p>
        </div>

        <!-- Recent Searches -->
        <div v-if="recent.length" class="card p-5 text-left space-y-3">
          <div
            class="flex items-center gap-2 text-sm font-semibold text-gray-700 dark:text-gray-300"
          >
            <Clock :size="14" /> Pencarian Terakhir
          </div>
          <div class="flex flex-wrap gap-2">
            <button
              v-for="id in recent"
              :key="id"
              @click="useRecent(id)"
              class="px-3 py-1.5 rounded-lg bg-gray-100 dark:bg-gray-700 text-sm font-medium text-gray-700 dark:text-gray-300 hover:bg-primary-100 hover:text-primary-700 dark:hover:bg-primary-900/40 dark:hover:text-primary-400 transition-all"
            >
              User #{{ id }}
            </button>
          </div>
        </div>

        <!-- Quick Access -->
        <div class="text-sm text-gray-500 dark:text-gray-400">
          Coba langsung:
          <span
            v-for="id in [1, 42, 100, 500, 1000]"
            :key="id"
            @click="useRecent(id)"
            class="ml-2 text-primary-600 dark:text-primary-400 font-medium cursor-pointer hover:underline"
          >
            #{{ id }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: all 0.2s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}
</style>
