import { defineStore } from "pinia";
import { ref, computed } from "vue";
import { recommendationService } from "../services";

export const useRecommendationStore = defineStore("recommendations", () => {
  const items = ref([]);
  const total = ref(0);
  const currentUser = ref(null);
  const loading = ref(false);
  const error = ref(null);
  const page = ref(1);
  const limit = ref(20);

  const skip = computed(() => (page.value - 1) * limit.value);
  const totalPages = computed(() => Math.ceil(total.value / limit.value));

  async function fetchRecommendations(userId, resetPage = true) {
    loading.value = true;
    error.value = null;
    if (resetPage) page.value = 1;
    try {
      currentUser.value = userId;
      const data = await recommendationService.getByUser(userId, {
        skip: skip.value,
        limit: limit.value,
      });
      items.value = data.data;
      total.value = data.total;
    } catch (e) {
      error.value = e.message || "Gagal memuat rekomendasi";
      items.value = [];
      total.value = 0;
    } finally {
      loading.value = false;
    }
  }

  async function goToPage(newPage) {
    page.value = newPage;
    await fetchRecommendations(currentUser.value, false);
  }

  function reset() {
    items.value = [];
    total.value = 0;
    currentUser.value = null;
    error.value = null;
    page.value = 1;
  }

  return {
    items,
    total,
    currentUser,
    loading,
    error,
    page,
    limit,
    totalPages,
    fetchRecommendations,
    goToPage,
    reset,
  };
});
