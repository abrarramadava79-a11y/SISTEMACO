<script setup>
import { ref, onMounted, watch, computed } from "vue";
import { useRouter, useRoute } from "vue-router";
import {
  Search,
  ArrowRight,
  Star,
  ShoppingBag,
  Truck,
  Shield,
  RefreshCw,
  ChevronRight,
  ChevronUp,
  Sparkles,
  Filter,
  X,
} from "@lucide/vue";
import { formatNumber, createRipple } from "../utils/helpers";
import api from "../services/api";
import RecommendationCard from "../components/RecommendationCard.vue";

// =====================================================================
// INISIALISASI ROUTER & STATE GLOBAL
// =====================================================================
// Vue Router digunakan untuk navigasi antar halaman dan mengambil parameter query (URL).
const router = useRouter();
const route = useRoute();

// State reaktif untuk animasi statistik pada bagian bawah halaman
const countVals = ref({ users: 0, products: 0, recs: 0 });

// =====================================================================
// DATA STATIS (BANNER, KEUNTUNGAN, & KATEGORI)
// =====================================================================

const banners = [
  {
    bg: "from-orange-500 to-red-500",
    title: "Belanja Lebih Hemat!",
    sub: "Promo spesial untuk pengguna baru. Diskon hingga 50%!",
    emoji: "🛍️",
  },
  {
    bg: "from-purple-500 to-pink-500",
    title: "Rekomendasi Personal",
    sub: "Model Sistem Rekomendasi memilihkan produk terbaik khusus untukmu.",
    emoji: "✨",
  },
  {
    bg: "from-blue-500 to-cyan-500",
    title: "Gratis Ongkos Kirim",
    sub: "Untuk setiap pembelian di atas Rp 50.000",
    emoji: "🚀",
  },
];
// Variabel reaktif untuk mengontrol banner yang aktif secara otomatis
const activeBanner = ref(0);

// =====================================================================
// STATE MANAJEMEN PRODUK & PAGINATION
// =====================================================================
// Menyimpan daftar produk yang diambil dari backend (database)
const productsList = ref([]);
// Indikator status pemuatan (loading state) saat melakukan pemanggilan API (fetch data)
const isLoadingProducts = ref(true);
const fetchErrorMsg = ref("");

// Konfigurasi Pagination (Pembagian Halaman)
const currentPage = ref(1); // Halaman yang sedang aktif saat ini
const limit = 20; // Batas jumlah entitas data per halaman
const totalProducts = ref(0); // Total keseluruhan data produk yang tersedia
// Mengkalkulasi total halaman menggunakan computed property (Reaktif berdasarkan totalProducts)
const totalPages = computed(() => Math.ceil(totalProducts.value / limit));

// =====================================================================
// STATE AUTENTIKASI & FILTER PENCARIAN
// =====================================================================
// Variabel untuk menyimpan identitas pengguna yang sedang terautentikasi melalui Local Storage
const userId = ref(null);
const username = ref("");

// Mengambil parameter query URL untuk kebutuhan filtering data
const activeCategory = computed(() => route.query.category || null);
const searchQuery = computed(() => route.query.search || null);
// Mode untuk mengabaikan personalisasi dan menampilkan seluruh database produk
const viewAll = computed(() => route.query.view === "all");

const perks = [
  { icon: Truck, title: "Gratis Ongkir", desc: "Untuk pembelian > Rp50rb" },
  { icon: Shield, title: "Belanja Aman", desc: "Jaminan uang kembali 7 hari" },
  { icon: RefreshCw, title: "Easy Return", desc: "Pengembalian mudah & cepat" },
  {
    icon: Star,
    title: "Rekomendasi Pintar",
    desc: "Dipilihkan Model Sistem Rekomendasi khusus untuk kamu",
  },
];

const categories = [
  { name: "Buah & Sayur", emoji: "🥦", dept: "produce" },
  { name: "Minuman", emoji: "🥤", dept: "beverages" },
  { name: "Snack", emoji: "🍿", dept: "snacks" },
  { name: "Susu & Telur", emoji: "🥛", dept: "dairy eggs" },
  { name: "Daging", emoji: "🥩", dept: "meat seafood" },
  { name: "Roti & Kue", emoji: "🍞", dept: "bakery" },
  { name: "Frozen", emoji: "🧊", dept: "frozen" },
  { name: "Perawatan", emoji: "🧴", dept: "personal care" },
  { name: "Sarapan", emoji: "🥞", dept: "breakfast" },
  { name: "Pantry", emoji: "🧂", dept: "pantry" },
  { name: "Makanan Kaleng", emoji: "🥫", dept: "canned goods" },
  { name: "Deli", emoji: "🥓", dept: "deli" },
  { name: "Pasta & Kering", emoji: "🍝", dept: "dry goods pasta" },
  { name: "Kebutuhan Rumah", emoji: "🧹", dept: "household" },
  { name: "Bayi", emoji: "🍼", dept: "babies" },
  { name: "Hewan Peliharaan", emoji: "🐶", dept: "pets" },
  { name: "Internasional", emoji: "🌎", dept: "international" },
  { name: "Alkohol", emoji: "🍷", dept: "alcohol" },
  { name: "Grosir", emoji: "⚖️", dept: "bulk" },
  { name: "Lainnya", emoji: "📦", dept: "other" },
  { name: "Tanpa Kategori", emoji: "❓", dept: "missing" },
];

const showAllCategories = ref(false);
const visibleCategories = computed(() => {
  return showAllCategories.value ? categories : categories.slice(0, 7);
});

// =====================================================================
// FUNGSI INTI: LOAD PRODUCTS (PENGAMBILAN DATA PRODUK)
// =====================================================================
/**
 * Fungsi asinkronus (async) untuk mengambil data produk dari REST API Backend.
 * Fungsi ini bertugas menangani beberapa skenario logika:
 * 1. Mode Pencarian (Search)
 * 2. Mode Kategori (Category Filtering) dengan Injeksi Rekomendasi
 * 3. Mode Tampilan Default (Rekomendasi Personal vs Seluruh Produk Database)
 */
async function loadProducts() {
  isLoadingProducts.value = true;
  fetchErrorMsg.value = "";

  // Mengambil session identitas pengguna lokal
  const storedUserId = localStorage.getItem("user_id");
  const parsedId = parseInt(storedUserId, 10);
  userId.value =
    !storedUserId || isNaN(parsedId) || parsedId <= 0 ? null : parsedId;

  const storedUsername = localStorage.getItem("username");
  username.value =
    storedUsername === "null" || storedUsername === "undefined"
      ? ""
      : storedUsername || "";

  // Menghitung indeks offset untuk logika pagination database (Skip/Offset)
  const skip = (currentPage.value - 1) * limit;

  try {
    if (searchQuery.value) {
      // Skenario 1: Pengguna melakukan kueri pencarian teks
      const res = await api.get("/products", {
        params: { search: searchQuery.value, limit, skip },
      });
      totalProducts.value = res.data.total;
      productsList.value = res.data.data.map((p) => ({
        product_id: p.product_id,
        product_name: p.product_name,
        department: p.department_name,
        aisle: p.aisle_name,
        rank_position: null,
        recommendation_score: 0,
        is_repeat_item: 0,
      }));
    } else if (activeCategory.value) {
      // Skenario 2: Filter Berdasarkan Kategori Departemen Produk
      let recsForCategory = [];

      // Jika pengguna sudah login, sistem akan mengekstrak produk rekomendasi
      // yang secara spesifik masuk ke dalam kategori yang sedang difilter.
      if (userId.value) {
        try {
          const resRecs = await api.get(`/recommendations/${userId.value}`, {
            params: { limit: 100 },
          });
          recsForCategory = resRecs.data.data.filter(
            (r) =>
              r.department &&
              r.department.toLowerCase() === activeCategory.value.toLowerCase(),
          );
        } catch (e) {
          console.error("Gagal mengambil data rekomendasi personal", e);
        }
      }

      // Mengambil seluruh produk secara konvensional (non-personalisasi) pada kategori tersebut
      const resProducts = await api.get("/products", {
        params: { department: activeCategory.value, limit, skip },
      });
      totalProducts.value = resProducts.data.total;

      // Menghindari redudansi (duplikasi) dengan mengeksklusi item yang sudah ada di array rekomendasi
      const recIds = new Set(recsForCategory.map((r) => r.product_id));
      const regularProducts = resProducts.data.data
        .filter((p) => !recIds.has(p.product_id))
        .map((p) => ({
          product_id: p.product_id,
          product_name: p.product_name,
          department: p.department_name,
          aisle: p.aisle_name,
          rank_position: null,
          recommendation_score: 0,
          is_repeat_item: 0,
        }));

      // Menggabungkan (inject) produk rekomendasi personal di posisi paling atas (hanya pada Halaman 1)
      if (currentPage.value === 1) {
        productsList.value = [...recsForCategory, ...regularProducts];
      } else {
        productsList.value = regularProducts;
      }
    } else {
      // Skenario 3: Umpan Beranda (Default Feed)
      if (userId.value && !viewAll.value) {
        // Mode Autentikasi: Menampilkan hasil Model Sistem Rekomendasi Personal
        // yang secara spesifik dihitung berdasarkan riwayat transaksi pengguna.
        const res = await api.get(`/recommendations/${userId.value}`, {
          params: { limit, skip },
        });
        totalProducts.value = res.data.total;
        productsList.value = res.data.data;
      } else {
        // Mode Publik / Mode View All: Menampilkan enumerasi basis data secara keseluruhan
        // berurutan dengan menggunakan kontrol pagination konvensional.
        const resProducts = await api.get("/products", {
          params: { limit, skip },
        });
        totalProducts.value = resProducts.data.total;
        productsList.value = resProducts.data.data.map((p) => ({
          product_id: p.product_id,
          product_name: p.product_name,
          department: p.department_name,
          aisle: p.aisle_name,
          rank_position: null,
          recommendation_score: 0,
          is_repeat_item: 0,
        }));
      }
    }
  } catch (err) {
    console.error(
      "Terjadi kesalahan pada pemanggilan antarmuka API Backend:",
      err,
    );
    fetchErrorMsg.value = String(err.message || err.detail || err);
    productsList.value = [];
    totalProducts.value = 0;
  } finally {
    // Mematikan state loading setelah sinkronisasi data selesai (berhasil/gagal)
    isLoadingProducts.value = false;
  }
}

// =====================================================================
// FUNGSI BANTUAN KONTROL HALAMAN (PAGINATION HANDLERS)
// =====================================================================

/** Menggeser indeks antarmuka ke halaman sebelumnya */
function prevPage() {
  if (currentPage.value > 1) {
    currentPage.value--;
    loadProducts();
    document
      .getElementById("feed-section")
      ?.scrollIntoView({ behavior: "smooth" });
  }
}

/** Menggeser indeks antarmuka ke halaman selanjutnya */
function nextPage() {
  if (currentPage.value < totalPages.value) {
    currentPage.value++;
    loadProducts();
    document
      .getElementById("feed-section")
      ?.scrollIntoView({ behavior: "smooth" });
  }
}

// =====================================================================
// FUNGSI NAVIGASI & ANTARMUKA
// =====================================================================

/**
 * Mengarahkan pengguna ke halaman detail produk spesifik.
 * Parameter '?from=' digunakan untuk melacak (tracking) perilaku klik
 * agar data interaksi dapat direkam untuk melatih ulang Model Sistem Rekomendasi.
 */
function openDetail(item) {
  router.push(
    `/products/${item.product_id}${userId.value ? "?from=" + userId.value : ""}`,
  );
}

/** Menghapus seluruh filter kueri URL dan mereset antarmuka ke tampilan beranda. */
function clearFilters() {
  router.push("/");
}

// =====================================================================
// FUNGSI ANIMASI VISUAL (COUNTER)
// =====================================================================
/**
 * Fungsi utilitas untuk menganimasi peningkatan angka statistik.
 * Menggunakan pendekatan requestAnimationFrame untuk rendering performa tinggi
 * dan fungsi pelonggaran kubik (cubic easing) untuk transisi yang mulus.
 */
function animateCount(target, key, duration = 1800) {
  const start = Date.now();
  const tick = () => {
    const progress = Math.min((Date.now() - start) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    countVals.value[key] = Math.floor(target * eased);
    if (progress < 1) requestAnimationFrame(tick);
    else countVals.value[key] = target;
  };
  requestAnimationFrame(tick);
}

// =====================================================================
// SIKLUS HIDUP KOMPONEN (LIFECYCLE HOOKS)
// =====================================================================

/** Hook onMounted dieksekusi setelah komponen dirender ke dalam DOM (Document Object Model) */
onMounted(() => {
  // 1. Memulai sinkronisasi data produk dari backend
  loadProducts();

  // 2. Memicu animasi counter statistik setelah penundaan singkat
  setTimeout(() => {
    animateCount(20624, "users", 1800);
    animateCount(43813, "products", 2000);
    animateCount(412480, "recs", 2200);
  }, 400);

  // 3. Menjadwalkan pergantian banner hero otomatis (Carousel)
  setInterval(() => {
    activeBanner.value = (activeBanner.value + 1) % banners.length;
  }, 4000);
});

/**
 * Vue Watcher untuk mendeteksi perubahan parameter URL (Kategori / Pencarian).
 * Memicu reset halaman kembali ke posisi 1 dan memuat ulang data produk.
 */
watch(
  () => route.query,
  () => {
    currentPage.value = 1;
    loadProducts();
  },
  { deep: true },
);
</script>

<template>
  <div>
    <!-- ── HERO BANNER (Dihilangkan Sesuai Revisi) ─────────────────
    <section class="relative overflow-hidden">
      <div class="relative">
        <TransitionGroup name="banner">
          <div v-for="(b, i) in banners" :key="i" v-show="activeBanner === i"
            :class="`bg-gradient-to-r ${b.bg} py-16 px-4`">
            <div class="container-main flex flex-col md:flex-row items-center gap-8">
              <div class="text-white space-y-5 flex-1 animate-slide-up text-center md:text-left">
                <div class="inline-block px-4 py-1.5 bg-white/20 rounded-full text-sm font-semibold">
                  🛒 RekoMart
                </div>
                <h1 class="text-4xl md:text-5xl font-black leading-tight">{{ b.title }}</h1>
                <p class="text-white/85 text-lg max-w-md">{{ b.sub }}</p>
              </div>
              <div class="text-8xl animate-float flex-shrink-0">{{ b.emoji }}</div>
            </div>
          </div>
        </TransitionGroup>

        <div class="absolute bottom-4 left-1/2 -translate-x-1/2 flex gap-2">
          <button v-for="(_, i) in banners" :key="i" @click="activeBanner = i"
            :class="['w-2.5 h-2.5 rounded-full transition-all', i === activeBanner ? 'bg-white scale-125' : 'bg-white/50']" />
        </div>
      </div>
    </section>
    ───────────────────────────────────────────────────────────── -->

    <!-- ── REKOMENDASI UNTUKMU CTA (Hanya jika belum login) ─────── -->
    <section v-if="!userId" class="py-14 bg-white dark:bg-gray-900">
      <div class="container-main px-4">
        <div
          class="bg-gradient-to-r from-orange-50 to-amber-50 dark:from-gray-800 dark:to-gray-750 rounded-3xl p-8 md:p-12 flex flex-col md:flex-row items-center gap-8 border border-orange-100 dark:border-gray-700"
        >
          <div class="flex-1 space-y-4 text-center md:text-left">
            <div
              class="inline-flex items-center gap-2 px-3 py-1.5 bg-primary-100 dark:bg-primary-900/40 rounded-full"
            >
              <Sparkles
                :size="14"
                class="text-primary-600 dark:text-primary-400"
              />
              <span
                class="text-sm font-semibold text-primary-700 dark:text-primary-300"
                >Rekomendasi Personal</span
              >
            </div>
            <h2 class="text-3xl font-black text-gray-900 dark:text-white">
              Model Sistem Rekomendasi Personal
            </h2>
            <p class="text-gray-600 dark:text-gray-300 max-w-md">
              Model Sistem Rekomendasi menganalisis preferensi belanjamu dan
              memilihkan produk terbaik yang paling sesuai. Silakan login untuk
              pengalaman belanja personal.
            </p>
            <div
              class="flex flex-col sm:flex-row gap-3 justify-center md:justify-start"
            >
              <router-link
                to="/auth"
                @mousedown="createRipple"
                class="btn-primary px-8"
              >
                Masuk Sekarang <ArrowRight :size="16" />
              </router-link>
            </div>
          </div>
          <div class="flex flex-col items-center justify-center">
            <div class="text-9xl animate-float-slow">🛒</div>
            <div
              class="text-2xl font-black text-primary-600 dark:text-primary-400 mt-5"
            >
              Belanja Sekarang
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ── CATEGORY GRID (Shopee-style) ── -->
    <section
      class="py-8 bg-gray-50 dark:bg-gray-950 border-b border-gray-100 dark:border-gray-800"
    >
      <div class="container-main px-4">
        <h2
          class="text-lg font-black text-gray-900 dark:text-white mb-5 flex items-center gap-2"
        >
          <Filter :size="18" class="text-primary-500" /> Kategori Pilihan
        </h2>
        <div class="grid grid-cols-4 md:grid-cols-8 gap-4">
          <button
            v-for="cat in visibleCategories"
            :key="cat.dept"
            @click="router.push({ path: '/', query: { category: cat.dept } })"
            :class="[
              'flex flex-col items-center justify-center gap-2 p-3 rounded-2xl bg-white dark:bg-gray-800 border transition-all hover:shadow-md hover:-translate-y-1',
              activeCategory === cat.dept
                ? 'border-primary-500 ring-2 ring-primary-500/20'
                : 'border-gray-100 dark:border-gray-700',
            ]"
          >
            <span class="text-3xl">{{ cat.emoji }}</span>
            <span
              class="text-[11px] font-bold text-gray-700 dark:text-gray-200 text-center leading-tight"
              >{{ cat.name }}</span
            >
          </button>

          <!-- Toggle Button -->
          <button
            @click="showAllCategories = !showAllCategories"
            class="flex flex-col items-center justify-center gap-2 p-3 rounded-2xl bg-primary-50 dark:bg-primary-900/30 border border-primary-100 dark:border-primary-800 transition-all hover:shadow-md hover:-translate-y-1 text-primary-600 dark:text-primary-400"
          >
            <div
              class="w-8 h-8 rounded-full bg-white dark:bg-gray-800 flex items-center justify-center shadow-sm text-primary-500"
            >
              <ChevronRight v-if="!showAllCategories" :size="20" />
              <ChevronUp v-else :size="20" />
            </div>
            <span class="text-[11px] font-bold text-center leading-tight">
              {{ showAllCategories ? "Lebih Sedikit" : "Lainnya" }}
            </span>
          </button>
        </div>
      </div>
    </section>

    <!-- ── PRODUCTS GRID ──────── -->
    <section id="feed-section" class="py-10 bg-white dark:bg-gray-900">
      <div class="container-main px-4">
        <!-- Feed Header -->
        <div
          class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8"
        >
          <div>
            <div class="flex items-center gap-2">
              <h2 class="text-2xl font-black text-gray-900 dark:text-white">
                <span v-if="searchQuery"
                  >Hasil Pencarian untuk "{{ searchQuery }}"</span
                >
                <span v-else-if="activeCategory"
                  >Kategori:
                  {{
                    categories.find((c) => c.dept === activeCategory)?.name
                  }}</span
                >
                <span v-else-if="viewAll || !userId">Semua Produk</span>
                <span v-else>Khusus untuk Kamu</span>
              </h2>
            </div>
            <p
              v-if="searchQuery || activeCategory || viewAll || !userId"
              class="text-sm text-gray-500 dark:text-gray-400 mt-1"
            >
              <span v-if="searchQuery"
                >Berikut adalah produk-produk yang cocok dengan kriteria
                Anda.</span
              >
              <span v-else-if="activeCategory">Produk dalam kategori ini.</span>
              <span v-else
                >Jelajahi beragam produk terbaik dari toko kami.</span
              >
            </p>
          </div>

          <!-- Filter Clear Button / View All Products Button -->
          <button
            v-if="searchQuery || activeCategory || viewAll"
            @click="clearFilters"
            class="flex items-center gap-1.5 px-4 py-2 border border-gray-200 dark:border-gray-700 text-gray-600 dark:text-gray-300 text-xs font-bold rounded-xl hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors ml-auto sm:ml-0"
          >
            <X :size="14" />
            {{
              viewAll && !searchQuery && !activeCategory
                ? "Kembali"
                : "Bersihkan Filter"
            }}
          </button>
          <button
            v-else
            @click="router.push({ path: '/', query: { view: 'all' } })"
            class="flex items-center gap-1.5 px-4 py-2 border border-gray-200 dark:border-gray-700 text-gray-600 dark:text-gray-300 text-xs font-bold rounded-xl hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors ml-auto sm:ml-0"
          >
            Lihat Semua Produk
          </button>
        </div>

        <!-- Skeleton Loading -->
        <div
          v-if="isLoadingProducts"
          class="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-4"
        >
          <div
            v-for="i in 10"
            :key="i"
            class="h-80 bg-gray-100 dark:bg-gray-800 rounded-2xl animate-pulse"
          ></div>
        </div>

        <!-- No Products Found -->
        <div
          v-else-if="productsList.length === 0"
          class="text-center py-20 bg-gray-50 dark:bg-gray-800/30 rounded-3xl border border-dashed border-gray-200 dark:border-gray-850"
        >
          <div class="text-5xl mb-4">🔍</div>
          <h3 class="font-bold text-gray-900 dark:text-white text-lg mb-1">
            Produk tidak ditemukan
          </h3>
          <p class="text-gray-500 dark:text-gray-400 text-sm max-w-xs mx-auto">
            Coba cari kata kunci lain atau bersihkan filter pencarian.
          </p>
          <p
            v-if="fetchErrorMsg"
            class="mt-4 text-red-500 font-bold bg-red-100 p-2 rounded"
          >
            Error: {{ fetchErrorMsg }}
          </p>
          <button @click="clearFilters" class="btn-primary mt-4 py-2 px-6">
            Bersihkan Filter
          </button>
        </div>

        <!-- Products Feed -->
        <div
          v-else
          class="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-4"
        >
          <RecommendationCard
            v-for="(item, idx) in productsList"
            :key="item.product_id"
            :item="item"
            :index="idx"
            @click="openDetail"
          />
        </div>

        <!-- Pagination Controls -->
        <div
          v-if="totalPages > 1 && !isLoadingProducts"
          class="flex justify-center items-center gap-4 mt-10"
        >
          <button
            @click="prevPage"
            :disabled="currentPage === 1"
            class="px-4 py-2 bg-gray-100 dark:bg-gray-800 rounded-lg text-sm font-semibold text-gray-700 dark:text-gray-300 disabled:opacity-50 hover:bg-gray-200 dark:hover:bg-gray-700 transition-all"
          >
            Sebelumnya
          </button>
          <span
            class="text-sm font-bold text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 px-4 py-2 rounded-lg shadow-sm"
          >
            Halaman {{ currentPage }} dari {{ formatNumber(totalPages) }}
          </span>
          <button
            @click="nextPage"
            :disabled="currentPage === totalPages"
            class="px-4 py-2 bg-gray-100 dark:bg-gray-800 rounded-lg text-sm font-semibold text-gray-700 dark:text-gray-300 disabled:opacity-50 hover:bg-gray-200 dark:hover:bg-gray-700 transition-all"
          >
            Selanjutnya
          </button>
        </div>
      </div>
    </section>

    <!-- ── PERKS BAR ─────────────────────────────────── -->
    <section
      class="bg-gray-50 dark:bg-gray-800 border-y border-gray-100 dark:border-gray-700 py-6"
    >
      <div class="container-main px-4 grid grid-cols-2 md:grid-cols-4 gap-4">
        <div
          v-for="perk in perks"
          :key="perk.title"
          class="flex items-center gap-3"
        >
          <div
            class="w-10 h-10 rounded-xl bg-primary-100 dark:bg-primary-900/40 flex items-center justify-center flex-shrink-0"
          >
            <component
              :is="perk.icon"
              :size="18"
              class="text-primary-600 dark:text-primary-400"
            />
          </div>
          <div>
            <p class="font-semibold text-sm text-gray-900 dark:text-white">
              {{ perk.title }}
            </p>
            <p class="text-xs text-gray-500 dark:text-gray-400">
              {{ perk.desc }}
            </p>
          </div>
        </div>
      </div>
    </section>

    <!-- ── STATS ─────────────────────────────────────── -->
    <section class="py-12 bg-primary-500 dark:bg-primary-700">
      <div class="container-main px-4">
        <div class="grid grid-cols-3 gap-4 text-center text-white">
          <div>
            <p class="text-3xl md:text-4xl font-black">
              {{ formatNumber(countVals.users) }}+
            </p>
            <p class="text-orange-100 text-sm mt-1">Pengguna Aktif</p>
          </div>
          <div>
            <p class="text-3xl md:text-4xl font-black">
              {{ formatNumber(countVals.products) }}+
            </p>
            <p class="text-orange-100 text-sm mt-1">Produk Tersedia</p>
          </div>
          <div>
            <p class="text-3xl md:text-4xl font-black">
              {{ formatNumber(countVals.recs) }}+
            </p>
            <p class="text-orange-100 text-sm mt-1">Rekomendasi Diberikan</p>
          </div>
        </div>
      </div>
    </section>

    <!-- Footer -->
    <footer class="bg-gray-900 dark:bg-gray-950 text-gray-400 py-10 px-4">
      <div class="container-main">
        <div
          class="flex flex-col md:flex-row items-center justify-between gap-6"
        >
          <div class="flex items-center gap-2 flex-1">
            <div
              class="w-8 h-8 rounded-lg bg-gradient-to-br from-primary-500 to-orange-600 flex items-center justify-center"
            >
              <ShoppingBag :size="14" class="text-white" />
            </div>
            <span class="font-black text-xl text-white"
              >Reko<span class="text-primary-500">Mart</span></span
            >
          </div>
          <p class="text-sm text-center flex-1">
            Sistem Rekomendasi E-Commerce
          </p>
          <p class="text-xs text-right flex-1">&copy; Abrar Ramadava</p>
        </div>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.banner-enter-active,
.banner-leave-active {
  transition: opacity 0.5s ease;
}
.banner-enter-from,
.banner-leave-to {
  opacity: 0;
}
.banner-leave-active {
  position: absolute;
  width: 100%;
}
</style>
