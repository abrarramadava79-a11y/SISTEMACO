<script setup>
import { ref, onMounted, computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import {
  ChevronLeft,
  ChevronRight,
  Package,
  Tag,
  LayoutGrid,
  Star,
  ShoppingCart,
  Heart,
  Share2,
  Shield,
  Truck,
  RefreshCw,
  Check,
  Sparkles,
} from "@lucide/vue";
import { productService } from "../services";
import {
  getDeptColor,
  getDeptEmoji,
  getFakePrice,
  getStarRating,
  getInitials,
  formatNumber,
  createRipple,
} from "../utils/helpers";
import LoadingSkeleton from "../components/LoadingSkeleton.vue";

const route = useRoute();
const router = useRouter();

const product = ref(null);
const loading = ref(true);
const error = ref(null);
const wishlisted = ref(false);
const addedToCart = ref(false);

const fromUser = computed(() => route.query.from || null);
const color = computed(() =>
  product.value
    ? getDeptColor(product.value.department_name)
    : "from-gray-400 to-gray-500",
);
const emoji = computed(() =>
  product.value ? getDeptEmoji(product.value.department_name) : "🛍️",
);
const price = computed(() =>
  product.value ? getFakePrice(product.value.product_id) : "0",
);
const stars = computed(() =>
  product.value ? parseFloat(getStarRating(0.7)) : 4.2,
);
const reviewCount = computed(() =>
  product.value ? ((product.value.product_id * 17 + 50) % 950) + 50 : 0,
);
const soldCount = computed(() =>
  product.value ? ((product.value.product_id * 23 + 100) % 5000) + 200 : 0,
);
const fullStars = computed(() => Math.floor(stars.value));
const hasHalf = computed(() => stars.value - fullStars.value >= 0.5);

function addToCart() {
  const storedUserId = localStorage.getItem("user_id");
  const parsedId = parseInt(storedUserId, 10);
  if (!storedUserId || isNaN(parsedId) || parsedId <= 0) {
    router.push("/auth");
    return;
  }

  addedToCart.value = true;
  setTimeout(() => {
    addedToCart.value = false;
  }, 2000);
}

async function load() {
  loading.value = true;
  error.value = null;
  try {
    product.value = await productService.getById(route.params.productId);
  } catch (e) {
    error.value = e.message || "Produk tidak ditemukan";
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

<template>
  <div class="min-h-screen bg-gray-50 dark:bg-gray-950">
    <!-- Breadcrumb -->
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
        <button
          v-if="fromUser"
          @click="router.push(`/recommendations/${fromUser}`)"
          class="hover:text-primary-500 transition-colors"
        >
          Rekomendasi #{{ fromUser }}
        </button>
        <ChevronRight v-if="fromUser" :size="13" />
        <span class="text-gray-900 dark:text-white font-medium line-clamp-1">{{
          product?.product_name ?? "Detail Produk"
        }}</span>
      </div>
    </div>

    <div class="container-main px-4 py-8">
      <!-- Skeleton -->
      <template v-if="loading">
        <div
          class="bg-white dark:bg-gray-800 rounded-2xl overflow-hidden border border-gray-100 dark:border-gray-700"
        >
          <div class="skeleton h-72 rounded-none" />
          <div class="p-6 space-y-4">
            <LoadingSkeleton type="text" :count="6" />
          </div>
        </div>
      </template>

      <!-- Error -->
      <template v-else-if="error">
        <div
          class="bg-white dark:bg-gray-800 rounded-2xl p-16 text-center space-y-4 border border-gray-100 dark:border-gray-700"
        >
          <div class="text-6xl">😕</div>
          <p class="text-gray-500 dark:text-gray-400">{{ error }}</p>
          <button
            @click="load"
            class="btn-primary flex items-center gap-2 mx-auto"
          >
            <RefreshCw :size="14" /> Coba Lagi
          </button>
        </div>
      </template>

      <!-- Product Detail -->
      <template v-else-if="product">
        <div class="grid md:grid-cols-5 gap-6 animate-scale-in">
          <!-- LEFT: Image -->
          <div class="md:col-span-2">
            <div
              :class="`rounded-2xl h-72 md:h-96 bg-gradient-to-br ${color} flex flex-col items-center justify-center gap-4 relative overflow-hidden border border-gray-100 dark:border-gray-700`"
            >
              <span class="text-8xl drop-shadow-xl">{{ emoji }}</span>
              <div
                class="text-white/70 text-sm font-medium bg-black/20 px-3 py-1 rounded-full capitalize"
              >
                {{ product.department_name }}
              </div>
              <!-- Share + Wishlist -->
              <div class="absolute top-4 right-4 flex flex-col gap-2">
                <button
                  @click="wishlisted = !wishlisted"
                  :class="[
                    'w-9 h-9 rounded-full bg-white/90 flex items-center justify-center shadow transition-all',
                    wishlisted ? 'text-red-500' : 'text-gray-400',
                  ]"
                >
                  <Heart :size="16" :class="wishlisted ? 'fill-red-500' : ''" />
                </button>
                <button
                  class="w-9 h-9 rounded-full bg-white/90 flex items-center justify-center shadow text-gray-400 hover:text-gray-600 transition-all"
                >
                  <Share2 :size="16" />
                </button>
              </div>
            </div>
          </div>

          <!-- RIGHT: Info -->
          <div class="md:col-span-3 space-y-5">
            <div
              class="bg-white dark:bg-gray-800 rounded-2xl p-6 border border-gray-100 dark:border-gray-700 space-y-5"
            >
              <!-- Category -->
              <div class="flex items-center gap-2">
                <span class="badge badge-orange capitalize">{{
                  product.department_name
                }}</span>
                <span class="badge badge-blue capitalize">{{
                  product.aisle_name
                }}</span>
                <span class="badge badge-green">
                  <Sparkles :size="10" /> Rekomendasi AI
                </span>
              </div>

              <!-- Product Name -->
              <h1
                class="text-2xl font-black text-gray-900 dark:text-white leading-snug"
              >
                {{ product.product_name }}
              </h1>

              <!-- Rating & Sold -->
              <div class="flex items-center gap-4 flex-wrap">
                <div class="flex items-center gap-1">
                  <Star
                    v-for="i in fullStars"
                    :key="`f${i}`"
                    :size="16"
                    class="text-amber-400 fill-amber-400"
                  />
                  <Star
                    v-if="hasHalf"
                    :size="16"
                    class="text-amber-400 fill-amber-200"
                  />
                  <Star
                    v-for="i in 5 - fullStars - (hasHalf ? 1 : 0)"
                    :key="`e${i}`"
                    :size="16"
                    class="text-gray-200 dark:text-gray-600"
                  />
                  <span
                    class="text-sm font-semibold text-gray-700 dark:text-gray-300 ml-1"
                    >{{ stars.toFixed(1) }}</span
                  >
                </div>
                <span class="text-sm text-gray-400"
                  >{{ reviewCount.toLocaleString() }} ulasan</span
                >
                <span class="text-sm text-gray-400"
                  >{{ soldCount.toLocaleString() }} terjual</span
                >
              </div>

              <!-- Price -->
              <div class="py-4 border-y border-gray-100 dark:border-gray-700">
                <p
                  class="text-3xl font-black text-primary-600 dark:text-primary-400"
                >
                  Rp {{ price }}
                </p>
                <p class="text-sm text-gray-400 mt-1">
                  Harga sudah termasuk pajak
                </p>
              </div>

              <!-- Details Grid -->
              <div class="grid grid-cols-2 gap-3">
                <div
                  class="bg-gray-50 dark:bg-gray-700/50 rounded-xl p-3 space-y-0.5"
                >
                  <p
                    class="text-xs text-gray-400 font-medium uppercase tracking-wide"
                  >
                    Departemen
                  </p>
                  <p
                    class="font-semibold text-gray-900 dark:text-white text-sm capitalize"
                  >
                    {{ product.department_name }}
                  </p>
                </div>
                <div
                  class="bg-gray-50 dark:bg-gray-700/50 rounded-xl p-3 space-y-0.5"
                >
                  <p
                    class="text-xs text-gray-400 font-medium uppercase tracking-wide"
                  >
                    Kategori
                  </p>
                  <p
                    class="font-semibold text-gray-900 dark:text-white text-sm capitalize"
                  >
                    {{ product.aisle_name }}
                  </p>
                </div>
                <div
                  class="bg-gray-50 dark:bg-gray-700/50 rounded-xl p-3 space-y-0.5"
                >
                  <p
                    class="text-xs text-gray-400 font-medium uppercase tracking-wide"
                  >
                    SKU
                  </p>
                  <p
                    class="font-semibold text-gray-900 dark:text-white text-sm"
                  >
                    #{{ product.product_id }}
                  </p>
                </div>
                <div
                  class="bg-gray-50 dark:bg-gray-700/50 rounded-xl p-3 space-y-0.5"
                >
                  <p
                    class="text-xs text-gray-400 font-medium uppercase tracking-wide"
                  >
                    Status
                  </p>
                  <p
                    class="font-semibold text-emerald-600 dark:text-emerald-400 text-sm flex items-center gap-1"
                  >
                    <Check :size="13" /> Tersedia
                  </p>
                </div>
              </div>

              <!-- Perks -->
              <div class="space-y-2">
                <div
                  class="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-300"
                >
                  <Truck :size="15" class="text-primary-500" /> Gratis ongkir
                  untuk pembelian > Rp50rb
                </div>
                <div
                  class="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-300"
                >
                  <Shield :size="15" class="text-emerald-500" /> Jaminan uang
                  kembali 7 hari
                </div>
              </div>

              <!-- Action Buttons -->
              <div class="flex gap-3 pt-2">
                <button
                  @click="wishlisted = !wishlisted"
                  :class="[
                    'btn-outline py-3 px-4 flex items-center gap-2',
                    wishlisted
                      ? 'border-red-500 text-red-500 dark:border-red-400 dark:text-red-400'
                      : '',
                  ]"
                >
                  <Heart :size="16" :class="wishlisted ? 'fill-red-500' : ''" />
                  {{ wishlisted ? "Disimpan" : "Simpan" }}
                </button>
                <button
                  @click="addToCart"
                  @mousedown="createRipple"
                  :class="[
                    'btn-primary flex-1 py-3 flex items-center justify-center gap-2 text-base',
                    addedToCart ? 'bg-emerald-500 hover:bg-emerald-500' : '',
                  ]"
                >
                  <template v-if="addedToCart">
                    <Check :size="18" /> Ditambahkan!
                  </template>
                  <template v-else>
                    <ShoppingCart :size="18" /> Tambah ke Keranjang
                  </template>
                </button>
              </div>

              <!-- Back link -->
              <button
                v-if="fromUser"
                @click="router.push(`/recommendations/${fromUser}`)"
                class="btn-ghost w-full flex items-center justify-center gap-2 text-sm"
              >
                <ChevronLeft :size="14" /> Lihat Semua Rekomendasi untuk
                Pengguna #{{ fromUser }}
              </button>
            </div>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>
