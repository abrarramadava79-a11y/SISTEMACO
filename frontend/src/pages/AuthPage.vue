<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import {
  LogIn,
  User,
  KeyRound,
  Loader2,
  ArrowLeft,
  Info,
  ArrowRight,
  ShoppingBag,
} from "@lucide/vue";
import api from "../services/api";

// =====================================================================
// INISIALISASI ROUTER & STATE AUTENTIKASI
// =====================================================================
const router = useRouter();

// Variabel reaktif penampung kredensial input dari antarmuka pengguna
const userId = ref("");
const password = ref("");

// State manajemen antarmuka
const isLoading = ref(false);
const errorMessage = ref("");

// =====================================================================
// FUNGSI INTI: AUTENTIKASI (LOGIN)
// =====================================================================
/**
 * Fungsi asinkronus untuk menangani proses autentikasi pengguna.
 * Proses ini memvalidasi ID dan Password ke server (backend).
 * Apabila berhasil, identitas pengguna akan disimpan dalam Local Storage
 * untuk melacak personalisasi Model Rekomendasi di seluruh komponen aplikasi.
 */
async function handleLogin() {
  // Validasi keamanan form pada sisi klien (Client-side validation)
  if (!userId.value || !password.value) {
    errorMessage.value = "Mohon isi User ID dan Password";
    return;
  }

  // Mengubah state antarmuka menjadi mode proses (loading)
  isLoading.value = true;
  errorMessage.value = "";

  try {
    // Memanggil antarmuka REST API otentikasi melalui metode POST
    const res = await api.post("/users/login-by-id", {
      user_id: parseInt(userId.value, 10),
      password: password.value,
    });

    // Skenario Sukses:
    // API merespons dengan status sukses (200 OK) beserta data identitas pengguna.
    // Data ini kemudian dikonkatenasi ke persisten storage browser (Local Storage)
    // agar sesi pengguna tetap terjaga meskipun memuat ulang aplikasi.
    localStorage.setItem("user_id", res.data.user_id);
    localStorage.setItem("username", res.data.username);

    // Memicu trigger kustom ke Global Window Object agar komponen navigasi (Navbar)
    // dapat merespons perubahan status autentikasi tanpa memuat ulang DOM penuh.
    window.dispatchEvent(new Event("auth-change"));

    // Mengarahkan pengguna kembali ke Beranda (Landing Page)
    router.push("/");
  } catch (err) {
    // Skenario Gagal:
    // Menangkap respon error dari server (seperti 401 Unauthorized / 404 Not Found)
    if (err.response && err.response.data && err.response.data.detail) {
      errorMessage.value = err.response.data.detail;
    } else {
      errorMessage.value =
        "Gagal melakukan login. Periksa koneksi backend Anda.";
    }
  } finally {
    isLoading.value = false;
  }
}
</script>

<template>
  <div
    class="min-h-screen bg-gray-50 dark:bg-gray-950 flex flex-col justify-center py-12 sm:px-6 lg:px-8"
  >
    <div class="sm:mx-auto sm:w-full sm:max-w-md animate-slide-up">
      <div class="flex justify-center mb-6">
        <router-link
          to="/"
          class="flex items-center gap-2 hover:scale-105 transition-transform"
        >
          <div
            class="w-12 h-12 rounded-xl bg-gradient-to-br from-primary-500 to-orange-600 flex items-center justify-center shadow-lg"
          >
            <ShoppingBag :size="24" class="text-white" />
          </div>
          <span class="font-black text-3xl text-gray-900 dark:text-white"
            >Reko<span class="text-primary-500">Mart</span></span
          >
        </router-link>
      </div>
      <h2
        class="text-center text-3xl font-extrabold text-gray-900 dark:text-white"
      >
        Masuk ke Akun Anda
      </h2>
      <p class="mt-2 text-center text-sm text-gray-600 dark:text-gray-400">
        Gunakan ID pengguna dari dataset untuk mendapatkan rekomendasi personal
      </p>
    </div>

    <div class="mt-8 sm:mx-auto sm:w-full sm:max-w-md animate-scale-in">
      <div
        class="bg-white dark:bg-gray-900 py-8 px-4 shadow-xl sm:rounded-3xl sm:px-10 border border-gray-100 dark:border-gray-800 relative overflow-hidden"
      >
        <!-- Info hint -->
        <div
          class="mb-6 flex items-start gap-3 bg-blue-50 dark:bg-blue-950/40 border border-blue-100 dark:border-blue-900/50 rounded-xl p-3.5"
        >
          <Info :size="16" class="text-blue-500 flex-shrink-0 mt-0.5" />
          <p class="text-xs text-blue-700 dark:text-blue-300 leading-relaxed">
            Masukkan ID pengguna dari dataset. Contoh: ID
            <span class="font-bold font-mono">1</span> dengan password
            <span class="font-bold font-mono">123</span>
          </p>
        </div>

        <form class="space-y-6 relative z-10" @submit.prevent="handleLogin">
          <div>
            <label
              for="user-id"
              class="block text-sm font-bold text-gray-700 dark:text-gray-300 mb-2"
            >
              User ID
            </label>
            <input
              id="user-id"
              v-model="userId"
              type="number"
              min="1"
              required
              class="appearance-none block w-full px-4 py-3 border border-gray-200 dark:border-gray-700 rounded-xl shadow-sm placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 sm:text-sm dark:bg-gray-800 dark:text-white transition-all bg-gray-50 dark:bg-gray-800/50"
              placeholder="Contoh: 1"
            />
          </div>

          <div>
            <label
              for="password"
              class="block text-sm font-bold text-gray-700 dark:text-gray-300 mb-2"
            >
              Password
            </label>
            <input
              id="password"
              v-model="password"
              type="password"
              required
              class="appearance-none block w-full px-4 py-3 border border-gray-200 dark:border-gray-700 rounded-xl shadow-sm placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 sm:text-sm dark:bg-gray-800 dark:text-white transition-all bg-gray-50 dark:bg-gray-800/50"
              placeholder="Contoh: 123"
            />
          </div>

          <p
            v-if="errorMessage"
            class="text-sm text-red-500 font-bold bg-red-50 dark:bg-red-900/30 p-3 rounded-lg"
          >
            {{ errorMessage }}
          </p>

          <button
            type="submit"
            :disabled="isLoading"
            class="w-full flex justify-center py-3.5 px-4 border border-transparent rounded-xl shadow-md text-sm font-bold text-white bg-gradient-to-r from-primary-600 to-orange-500 hover:from-primary-700 hover:to-orange-600 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-70 transition-all hover:shadow-lg transform active:scale-95 gap-2 items-center"
          >
            <span v-if="isLoading">Memproses...</span>
            <template v-else>
              Masuk ke RekoMart
              <ArrowRight :size="18" />
            </template>
          </button>
        </form>

        <p
          class="mt-5 text-center text-xs text-gray-400 dark:text-gray-500 relative z-10"
        >
          Kembali ke beranda?
          <router-link
            to="/"
            class="font-bold text-primary-600 hover:text-primary-500 transition-colors"
            >Lihat produk</router-link
          >
        </p>

        <!-- Decorative blur element -->
        <div
          class="absolute -top-24 -right-24 w-48 h-48 bg-primary-500/10 rounded-full blur-3xl pointer-events-none"
        ></div>
        <div
          class="absolute -bottom-24 -left-24 w-48 h-48 bg-orange-500/10 rounded-full blur-3xl pointer-events-none"
        ></div>
      </div>
    </div>
  </div>
</template>
