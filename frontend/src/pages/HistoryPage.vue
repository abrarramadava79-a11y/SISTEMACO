<script setup>
import { ref, computed, watch, onMounted } from "vue";
import { useRouter, useRoute } from "vue-router";
import { Package, ChevronRight, Search } from "@lucide/vue";
import AppPagination from "../components/AppPagination.vue";
import LoadingSkeleton from "../components/LoadingSkeleton.vue";
import { useToastStore } from "../stores/useUIStore";
import { formatNumber } from "../utils/helpers";
import api from "../services/api";

const router = useRouter();
const route = useRoute();
const toast = useToastStore();

const userId = computed(() => {
  // bisa dari route params /history/:userId atau localStorage
  if (route.params.userId) return parseInt(route.params.userId);
  const stored = localStorage.getItem("user_id");
  return stored ? parseInt(stored) : null;
});

const historyItems = ref([]);
const totalHistory = ref(0);
const isLoadingHistory = ref(false);
const historyPage = ref(1);
const historyLimit = 20;
const totalHistoryPages = computed(() =>
  Math.ceil(totalHistory.value / historyLimit),
);

async function fetchHistory() {
  if (!userId.value || userId.value <= 0) return;
  isLoadingHistory.value = true;
  try {
    const skip = (historyPage.value - 1) * historyLimit;
    const res = await api.get(`/users/${userId.value}/history`, {
      params: { limit: historyLimit, skip },
    });
    historyItems.value = res.data.data;
    totalHistory.value = res.data.total;
  } catch (err) {
    console.error("Gagal memuat riwayat transaksi:", err);
    toast.error("Gagal memuat riwayat transaksi");
  } finally {
    isLoadingHistory.value = false;
  }
}

async function changeHistoryPage(page) {
  historyPage.value = page;
  await fetchHistory();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function openDetail(item) {
  router.push(`/products/${item.product_id}?from=${userId.value}`);
}

onMounted(() => {
  if (!userId.value) {
    toast.error("Silakan login terlebih dahulu");
    router.push("/auth");
    return;
  }
  fetchHistory();
});

watch(
  () => route.params.userId,
  (newVal, oldVal) => {
    if (newVal && newVal !== oldVal) {
      historyPage.value = 1;
      fetchHistory();
    }
  },
);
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
        <span class="text-gray-900 dark:text-white font-medium"
          >Pesanan Selesai</span
        >
      </div>
    </div>

    <div class="container-main px-4 py-6 space-y-6">
      <div
        class="mb-4 mt-2 border-b border-gray-100 dark:border-gray-800 pb-2 flex items-center justify-between"
      >
        <h2
          class="text-xl font-black text-gray-900 dark:text-white flex items-center gap-2"
        >
          <Package :size="20" class="text-primary-500" /> Pesanan Selesai ({{
            formatNumber(totalHistory)
          }}
          Produk)
        </h2>
        <button
          v-if="userId"
          @click="router.push('/search')"
          class="flex items-center gap-2 bg-gray-100 hover:bg-gray-200 dark:bg-gray-800 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300 border border-transparent px-4 py-2 rounded-xl text-sm font-medium transition-all"
        >
          <Search :size="14" /> Ganti Pengguna
        </button>
      </div>

      <!-- SKELETON LOGGING -->
      <template v-if="isLoadingHistory">
        <div
          class="text-sm text-gray-500 dark:text-gray-400 flex items-center gap-2 mb-4"
        >
          <div
            class="w-4 h-4 border-2 border-primary-500 border-t-transparent rounded-full animate-spin"
          />
          Memuat riwayat transaksi…
        </div>
        <div
          class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4"
        >
          <LoadingSkeleton type="card" :count="10" />
        </div>
      </template>

      <!-- EMPTY HISTORY -->
      <template v-else-if="historyItems.length === 0">
        <div
          class="bg-white dark:bg-gray-800 rounded-2xl p-8 text-center space-y-3 border border-gray-100 dark:border-gray-700 mb-6"
        >
          <div
            class="w-16 h-16 rounded-full bg-gray-50 dark:bg-gray-700/50 flex items-center justify-center mx-auto text-3xl"
          >
            📦
          </div>
          <h3 class="text-base font-bold text-gray-900 dark:text-white">
            Tidak Ada Pesanan Selesai
          </h3>
          <p class="text-gray-500 dark:text-gray-400 text-sm max-w-xs mx-auto">
            Kamu belum pernah melakukan pesanan sebelumnya.
          </p>
        </div>
      </template>

      <!-- HISTORY GRID -->
      <template v-else>
        <div
          class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4 mb-6"
        >
          <div
            v-for="item in historyItems"
            :key="item.product_id"
            class="bg-white dark:bg-gray-800 rounded-2xl border border-gray-100 dark:border-gray-700 overflow-hidden hover:shadow-xl hover:-translate-y-1 transition-all duration-300 group flex flex-col cursor-pointer relative"
            @click="openDetail(item)"
          >
            <!-- Badge Dibeli X Kali -->
            <div
              class="absolute top-2.5 right-2.5 z-10 bg-amber-500/90 backdrop-blur-sm text-white px-2 py-0.5 rounded-lg text-2xs font-extrabold shadow-sm flex items-center gap-1"
            >
              🔄 Dibeli {{ item.purchase_count }}x
            </div>

            <!-- Product Emoji -->
            <div
              class="relative pt-[100%] bg-gray-50 dark:bg-gray-700/40 overflow-hidden border-b border-gray-50 dark:border-gray-700/50"
            >
              <div
                class="absolute inset-0 flex items-center justify-center text-4xl group-hover:scale-110 transition-transform duration-500"
              >
                🛒
              </div>
            </div>

            <!-- Product Info -->
            <div class="p-4 flex flex-col flex-1">
              <p
                class="text-xs font-semibold text-primary-600 dark:text-primary-400 mb-1 uppercase tracking-wide"
              >
                {{ item.department_name }}
              </p>
              <h3
                class="font-bold text-gray-900 dark:text-white text-sm leading-snug mb-3 line-clamp-2 flex-1 group-hover:text-primary-600 transition-colors"
              >
                {{ item.product_name }}
              </h3>

              <!-- Footer Info -->
              <div
                class="mt-auto pt-2 border-t border-gray-50 dark:border-gray-700/50 flex flex-col gap-1 text-2xs text-gray-500 dark:text-gray-400"
              >
                <div class="flex justify-between">
                  <span>Aisle:</span>
                  <span
                    class="font-semibold text-gray-800 dark:text-gray-200"
                    >{{ item.aisle_name }}</span
                  >
                </div>
                <div class="flex justify-between">
                  <span>Order Terakhir:</span>
                  <span class="font-semibold text-gray-800 dark:text-gray-200"
                    >#{{ item.last_order_number }}</span
                  >
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- History Pagination -->
        <AppPagination
          :current-page="historyPage"
          :total-pages="totalHistoryPages"
          :total="totalHistory"
          @change="changeHistoryPage"
        />
      </template>
    </div>
  </div>
</template>
