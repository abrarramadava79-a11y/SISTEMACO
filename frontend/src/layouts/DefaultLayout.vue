<script setup>
import AppNavbar from "../components/AppNavbar.vue";
import AppToast from "../components/AppToast.vue";
import { ArrowUp } from "@lucide/vue";
import { useWindowScroll } from "@vueuse/core";
import { computed } from "vue";

const { y } = useWindowScroll();
const showTop = computed(() => y.value > 400);
</script>

<template>
  <div class="min-h-screen flex flex-col">
    <AppNavbar />
    <main class="flex-1">
      <RouterView v-slot="{ Component }">
        <Transition name="page" mode="out-in">
          <component :is="Component" :key="$route.fullPath" />
        </Transition>
      </RouterView>
    </main>

    <footer class="bg-gray-900 dark:bg-gray-950 text-gray-400 py-8 px-4 mt-16">
      <div class="container-main text-center space-y-2">
        <p class="text-sm">
          <span class="text-white font-semibold">RekoMart</span>-Sistem
          Rekomendasi E-Commerce dengan Hybrid CF+CBF & Reranking ACO
        </p>
        <p class="text-xs">Abrar {{ new Date().getFullYear() }}</p>
      </div>
    </footer>

    <!-- Back to Top -->
    <Transition name="fade">
      <button
        v-if="showTop"
        @click="window.scrollTo({ top: 0, behavior: 'smooth' })"
        class="fixed bottom-6 left-4 z-50 w-10 h-10 rounded-full bg-primary-500 text-white shadow-glow flex items-center justify-center hover:bg-primary-600 transition-all hover:-translate-y-1"
      >
        <ArrowUp :size="18" />
      </button>
    </Transition>

    <AppToast />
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
  transform: translateY(8px);
}
</style>
