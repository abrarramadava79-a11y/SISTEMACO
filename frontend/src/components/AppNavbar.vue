<script setup>
import { ref, onMounted } from "vue";
import { useRouter, useRoute } from "vue-router";
import {
  ShoppingCart,
  Search,
  Moon,
  Sun,
  Menu,
  X,
  Heart,
  LogOut,
  User,
  Package,
} from "@lucide/vue";
import { useDarkModeStore } from "../stores/useUIStore";
import { createRipple } from "../utils/helpers";

const router = useRouter();
const route = useRoute();
const dark = useDarkModeStore();
const menuOpen = ref(false);
const searchQuery = ref("");

const userId = ref(null);
const username = ref("");

dark.init();

const categories = [
  { name: "Buah & Sayur", emoji: "🥦", dept: "produce" },
  { name: "Minuman", emoji: "🥤", dept: "beverages" },
  { name: "Snack", emoji: "🍿", dept: "snacks" },
  { name: "Susu & Telur", emoji: "🥛", dept: "dairy eggs" },
  { name: "Daging", emoji: "🥩", dept: "meat seafood" },
  { name: "Roti & Kue", emoji: "🍞", dept: "bakery" },
  { name: "Frozen", emoji: "🧊", dept: "frozen" },
  { name: "Perawatan", emoji: "🧴", dept: "personal care" },
];

onMounted(() => {
  const storedUserId = localStorage.getItem("user_id");
  const parsedId = parseInt(storedUserId, 10);
  userId.value =
    !storedUserId || isNaN(parsedId) || parsedId <= 0 ? null : parsedId;
  username.value = localStorage.getItem("username") || "";
});

function logout() {
  localStorage.removeItem("user_id");
  localStorage.removeItem("username");
  window.location.href = "/";
}

function goSearch() {
  if (searchQuery.value.trim() !== "") {
    router.push({ path: "/", query: { search: searchQuery.value.trim() } });
  } else {
    router.push("/");
  }
}

function goCategory(dept) {
  router.push({ path: "/", query: { category: dept } });
}
</script>

<template>
  <div class="sticky top-0 z-50 bg-white dark:bg-gray-900 shadow-sm">
    <!-- Top Bar -->
    <div
      class="bg-primary-500 dark:bg-primary-700 text-white text-xs py-1.5 px-4 text-center"
    >
      <span v-if="userId"
        >🎉 Selamat datang kembali di RekoMart,
        <span class="font-bold">Halo, {{ userId }}</span
        >! Nikmati rekomendasi produk personal Anda hari ini.</span
      >
      <span v-else
        >🎉 Gratis Ongkir untuk setiap pembelian pertama! Silakan login untuk
        mendapatkan rekomendasi produk personal.</span
      >
    </div>

    <!-- Main Navbar -->
    <div class="border-b border-gray-100 dark:border-gray-700">
      <div class="container-main flex items-center gap-4 h-16 px-4">
        <!-- Logo -->
        <router-link
          to="/"
          class="flex items-center gap-1.5 flex-shrink-0 group"
        >
          <div
            class="w-8 h-8 rounded-lg bg-gradient-to-br from-primary-500 to-orange-600 flex items-center justify-center shadow-md"
          >
            <ShoppingCart :size="15" class="text-white" />
          </div>
          <span
            class="font-black text-xl text-gray-900 dark:text-white tracking-tight"
          >
            Reko<span class="text-primary-500">Mart</span>
          </span>
        </router-link>

        <!-- Search Bar -->
        <div
          class="flex-1 flex items-center gap-2 bg-gray-100 dark:bg-gray-700 rounded-xl px-4 py-2.5 max-w-xl"
        >
          <Search :size="16" class="text-gray-400 flex-shrink-0" />
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Cari produk di RekoMart..."
            class="flex-1 bg-transparent text-sm text-gray-700 dark:text-gray-200 placeholder-gray-400 focus:outline-none"
            @keyup.enter="goSearch"
          />
          <button
            @click="goSearch"
            @mousedown="createRipple"
            class="btn-primary py-1.5 px-4 text-sm rounded-lg"
          >
            Cari
          </button>
        </div>

        <!-- Right Icons (desktop) -->
        <div class="hidden md:flex items-center gap-3 flex-shrink-0">
          <button
            @click="dark.toggle"
            class="p-2 rounded-xl text-gray-500 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-700 transition-all"
          >
            <Sun v-if="dark.isDark" :size="18" />
            <Moon v-else :size="18" />
          </button>

          <template v-if="userId">
            <div
              class="flex items-center gap-1 bg-primary-50 dark:bg-primary-950/40 text-primary-700 dark:text-primary-400 px-3 py-1.5 rounded-xl text-sm font-semibold border border-primary-100 dark:border-primary-900/50"
            >
              <User :size="14" />
              <span>ID: {{ userId }}</span>
            </div>

            <!-- Link Pesanan Selesai -->
            <router-link
              to="/history"
              class="flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-800 transition-all text-sm font-semibold"
            >
              <Package :size="16" /> Pesanan
            </router-link>
            <button
              @click="logout"
              class="p-2 rounded-xl text-red-500 hover:bg-red-50 dark:hover:bg-red-950/30 transition-all flex items-center gap-1 text-sm font-bold"
            >
              <LogOut :size="16" /> Keluar
            </button>
          </template>
          <template v-else>
            <router-link
              to="/auth"
              class="px-4 py-2 text-sm font-bold text-gray-700 dark:text-gray-200 hover:text-primary-500 transition-all"
            >
              Masuk
            </router-link>
          </template>

          <button
            class="relative p-2 rounded-xl text-gray-500 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-700 transition-all"
          >
            <Heart :size="18" />
          </button>
          <button
            class="relative p-2 rounded-xl text-gray-500 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-700 transition-all"
          >
            <ShoppingCart :size="18" />
            <span
              class="absolute top-1 right-1 w-4 h-4 rounded-full bg-primary-500 text-white text-xs flex items-center justify-center font-bold"
              >0</span
            >
          </button>
        </div>

        <!-- Mobile Hamburger -->
        <button
          @click="menuOpen = !menuOpen"
          class="md:hidden p-2 rounded-xl hover:bg-gray-100 dark:hover:bg-gray-700 transition-all ml-auto"
        >
          <X
            v-if="menuOpen"
            :size="20"
            class="text-gray-600 dark:text-gray-300"
          />
          <Menu v-else :size="20" class="text-gray-600 dark:text-gray-300" />
        </button>
      </div>
    </div>

    <!-- Category Bar (desktop) -->
    <div
      class="hidden md:block border-b border-gray-100 dark:border-gray-700 bg-white dark:bg-gray-900"
    >
      <div
        class="container-main px-4 flex items-center gap-0 overflow-x-auto scrollbar-hide"
      >
        <button
          v-for="cat in categories"
          :key="cat.dept"
          @click="goCategory(cat.dept)"
          class="flex items-center gap-1.5 px-4 py-3 text-sm text-gray-600 dark:text-gray-300 hover:text-primary-600 dark:hover:text-primary-400 hover:bg-orange-50 dark:hover:bg-primary-900/20 transition-all whitespace-nowrap border-b-2 border-transparent hover:border-primary-500"
        >
          <span>{{ cat.emoji }}</span>
          <span class="font-medium">{{ cat.name }}</span>
        </button>
      </div>
    </div>

    <!-- Mobile Menu -->
    <Transition name="slide-down">
      <div
        v-if="menuOpen"
        class="md:hidden bg-white dark:bg-gray-800 border-t border-gray-100 dark:border-gray-700 p-4 space-y-4"
      >
        <!-- Auth Status on Mobile -->
        <div
          v-if="userId"
          class="flex items-center justify-between border-b border-gray-100 dark:border-gray-750 pb-3"
        >
          <div
            class="flex items-center gap-2 text-sm font-semibold text-gray-800 dark:text-gray-200"
          >
            <User :size="16" class="text-primary-500" />
            <span>ID: {{ userId }}</span>
          </div>
          <button
            @click="logout"
            class="text-xs font-bold text-red-500 flex items-center gap-1"
          >
            <LogOut :size="14" /> Keluar
          </button>
        </div>
        <div
          v-else
          class="flex gap-2 justify-end border-b border-gray-100 dark:border-gray-750 pb-3"
        >
          <router-link
            to="/auth"
            @click="menuOpen = false"
            class="btn-primary py-2 px-4 text-sm font-bold rounded-xl"
          >
            Masuk
          </router-link>
        </div>

        <div class="flex items-center gap-3 justify-between">
          <span class="text-sm font-medium text-gray-700 dark:text-gray-300"
            >Dark Mode</span
          >
          <button
            @click="dark.toggle"
            class="p-2 rounded-xl bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300"
          >
            <Sun v-if="dark.isDark" :size="16" />
            <Moon v-else :size="16" />
          </button>
        </div>
        <div
          v-if="userId"
          class="flex flex-col gap-2 border-b border-gray-100 dark:border-gray-750 pb-3"
        >
          <router-link
            to="/history"
            @click="menuOpen = false"
            class="flex items-center gap-2 text-sm font-semibold text-gray-700 dark:text-gray-200 p-2 hover:bg-gray-50 dark:hover:bg-gray-700 rounded-lg"
          >
            <Package :size="16" /> Pesanan Selesai
          </router-link>
        </div>
        <div class="grid grid-cols-4 gap-3">
          <button
            v-for="cat in categories"
            :key="cat.dept"
            @click="
              goCategory(cat.dept);
              menuOpen = false;
            "
            class="flex flex-col items-center gap-1 p-3 rounded-xl bg-gray-50 dark:bg-gray-700 hover:bg-orange-50 dark:hover:bg-primary-900/30 transition-all"
          >
            <span class="text-2xl">{{ cat.emoji }}</span>
            <span
              class="text-xs text-gray-600 dark:text-gray-300 text-center leading-tight"
              >{{ cat.name }}</span
            >
          </button>
        </div>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.2s ease;
}
.slide-down-enter-from,
.slide-down-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}
.scrollbar-hide {
  -ms-overflow-style: none;
  scrollbar-width: none;
}
.scrollbar-hide::-webkit-scrollbar {
  display: none;
}
</style>
