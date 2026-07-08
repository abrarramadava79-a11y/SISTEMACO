<script setup>
import { ref, watch, computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import {
  ChevronLeft,
  SlidersHorizontal,
  ShoppingBag,
  AlertCircle,
  Package,
  RefreshCw,
  ChevronRight,
  Search,
} from "@lucide/vue";
import { useRecommendationStore } from "../stores/useRecommendationStore";
import { useToastStore } from "../stores/useUIStore";
import api from "../services/api";
import RecommendationCard from "../components/RecommendationCard.vue";
import LoadingSkeleton from "../components/LoadingSkeleton.vue";
import AppPagination from "../components/AppPagination.vue";
import { formatNumber } from "../utils/helpers";

const route = useRoute();
const router = useRouter();
const store = useRecommendationStore();
const toast = useToastStore();

const userId = computed(() => parseInt(route.params.userId));
const sortBy = ref("rank");
const fallbackProducts = ref([]);

async function load() {
  if (!userId.value || userId.value <= 0) {
    toast.error("User ID tidak valid");
    router.push("/search");
    return;
  }

  await store.fetchRecommendations(userId.value);

  if (store.error) {
    if (
      store.error.includes("404") ||
      store.error.toLowerCase().includes("tidak ditemukan")
    )
      toast.warning(`Pengguna #${userId.value} tidak terdaftar`);
    else toast.error("Gagal memuat produk: " + store.error);
  }

  if (!store.error && store.items.length === 0) {
    try {
      const res = await api.get("/products", { params: { limit: 20 } });
      fallbackProducts.value = res.data.data;
    } catch (err) {
      console.error(err);
    }
  }
}

function openDetail(item) {
  router.push(`/products/${item.product_id}?from=${userId.value}`);
}

async function changePage(page) {
  await store.goToPage(page);
  window.scrollTo({ top: 0, behavior: "smooth" });
}

watch(() => route.params.userId, load, { immediate: true });
</script>

<template>
  <div class="min-h-screen bg-gray-50 dark:bg-gray-950">
    <!-- Sub-header breadcrumb -->
    <div
      class="bg-white dark:bg-gray-900 border-b border-gray-100 dark:border-gray-700"
    >
      <div
        class="container-main px-4 py-3 flex items-center gap-2 text-sm text-gray-500 dark:text-gray-400"
      >
        <router-link to="/" class="hover:text-primary-500 transition-colors"
          >Beranda</router-link
        >
        <ChevronRight :size="13" />
        <router-link
          to="/search"
          class="hover:text-primary-500 transition-colors"
          >Cari Pengguna</router-link
        >
        <ChevronRight :size="13" />
        <span class="text-gray-900 dark:text-white font-medium"
          >Pengguna #{{ userId }}</span
        >
      </div>
    </div>

    <div class="container-main px-4 py-6 space-y-6">
      <!-- ── SECTION: RECOMMENDATIONS ── -->
      <div
        class="mt-12 mb-4 border-b border-gray-100 dark:border-gray-800 pb-2 flex items-center justify-between"
      >
        <h2
          class="text-xl font-black text-gray-900 dark:text-white flex items-center gap-2"
        >
          <ShoppingBag :size="20" class="text-primary-500" /> Rekomendasi
          Personal (ACO)
        </h2>
      </div>

      <template v-if="store.loading">
        <div
          class="text-sm text-gray-500 dark:text-gray-400 flex items-center gap-2"
        >
          <div
            class="w-4 h-4 border-2 border-primary-500 border-t-transparent rounded-full animate-spin"
          />
          Memuat rekomendasi produk…
        </div>
        <div
          class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4"
        >
          <LoadingSkeleton type="card" :count="10" />
        </div>
      </template>

      <template v-else-if="store.error && store.items.length === 0">
        <div
          class="bg-white dark:bg-gray-800 rounded-2xl p-16 text-center space-y-5 border border-gray-100 dark:border-gray-700 animate-scale-in"
        >
          <div
            class="w-24 h-24 rounded-full bg-red-50 dark:bg-red-900/30 flex items-center justify-center mx-auto"
          >
            <AlertCircle :size="40" class="text-red-400" />
          </div>
          <div>
            <h2 class="text-xl font-bold text-gray-900 dark:text-white mb-2">
              Pengguna Tidak Ditemukan
            </h2>
            <p
              class="text-gray-500 dark:text-gray-400 text-sm max-w-sm mx-auto"
            >
              Pengguna dengan ID #{{ userId }} tidak terdaftar. Pastikan ID yang
              kamu masukkan berada di antara 1 – 20.624.
            </p>
          </div>
          <div class="flex gap-3 justify-center">
            <button @click="router.push('/search')" class="btn-primary">
              Cari Pengguna Lain
            </button>
            <button @click="load" class="btn-outline flex items-center gap-2">
              <RefreshCw :size="14" /> Coba Lagi
            </button>
          </div>
        </div>
      </template>

      <template v-else-if="!store.loading && store.items.length === 0">
        <div class="mb-6">
          <h2 class="text-xl font-bold text-gray-900 dark:text-white mb-2">
            Jelajahi Produk Kami
          </h2>
          <p class="text-gray-500 dark:text-gray-400 text-sm">
            Mulai belanja untuk mendapatkan rekomendasi personal di masa
            mendatang.
          </p>
        </div>

        <div
          class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4"
        >
          <div
            v-for="item in fallbackProducts"
            :key="item.product_id"
            class="bg-white dark:bg-gray-800 rounded-2xl border border-gray-100 dark:border-gray-700 overflow-hidden hover:shadow-xl transition-all duration-300 group flex flex-col cursor-pointer"
            @click="openDetail(item)"
          >
            <div
              class="relative pt-[100%] bg-gray-50 dark:bg-gray-700/50 overflow-hidden"
            >
              <div
                class="absolute inset-0 flex items-center justify-center text-4xl group-hover:scale-110 transition-transform duration-500"
              >
                🛍️
              </div>
            </div>

            <div class="p-4 flex flex-col flex-1">
              <p
                class="text-xs font-semibold text-primary-600 dark:text-primary-400 mb-1 line-clamp-1"
              >
                {{ item.department_name || "Umum" }}
              </p>
              <h3
                class="font-bold text-gray-900 dark:text-white text-sm leading-snug mb-3 line-clamp-2 flex-1 group-hover:text-primary-600 transition-colors"
              >
                {{ item.product_name }}
              </h3>

              <div class="mt-auto">
                <button
                  class="w-full py-2 bg-gray-100 hover:bg-primary-50 dark:bg-gray-700 dark:hover:bg-gray-600 text-gray-900 dark:text-white text-xs font-bold rounded-xl transition-colors"
                >
                  Lihat Detail
                </button>
              </div>
            </div>
          </div>
        </div>
      </template>

      <template v-else>
        <div class="flex items-center justify-between flex-wrap gap-3 mb-4">
          <p class="text-sm text-gray-600 dark:text-gray-400">
            Menampilkan
            <span class="font-semibold text-gray-900 dark:text-white">{{
              store.items.length
            }}</span>
            dari
            <span class="font-semibold text-gray-900 dark:text-white">{{
              formatNumber(store.total)
            }}</span>
            produk
          </p>
          <div class="flex items-center gap-2">
            <SlidersHorizontal :size="15" class="text-gray-400" />
            <select
              v-model="sortBy"
              class="text-sm border border-gray-200 dark:border-gray-600 rounded-lg px-3 py-1.5 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 focus:outline-none focus:ring-2 focus:ring-primary-400"
            >
              <option value="rank">Paling Relevan</option>
              <option value="score">Skor Tertinggi</option>
              <option value="name">Nama A-Z</option>
            </select>
          </div>
        </div>

        <div
          class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4"
        >
          <RecommendationCard
            v-for="(item, idx) in store.items"
            :key="item.product_id"
            :item="item"
            :index="idx"
            @click="openDetail"
          />
        </div>

        <AppPagination
          :current-page="store.page"
          :total-pages="store.totalPages"
          :total="store.total"
          @change="changePage"
        />
      </template>
    </div>
  </div>
</template>
