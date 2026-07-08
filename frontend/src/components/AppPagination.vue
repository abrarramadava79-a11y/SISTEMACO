<script setup>
import { computed } from "vue";
import { ChevronLeft, ChevronRight } from "@lucide/vue";

const props = defineProps({
  currentPage: { type: Number, required: true },
  totalPages: { type: Number, required: true },
  total: { type: Number, default: 0 },
});
const emit = defineEmits(["change"]);

const pages = computed(() => {
  const arr = [];
  const tp = props.totalPages;
  const cp = props.currentPage;
  if (tp <= 7) {
    for (let i = 1; i <= tp; i++) arr.push(i);
    return arr;
  }
  arr.push(1);
  if (cp > 3) arr.push("…");
  const start = Math.max(2, cp - 1);
  const end = Math.min(tp - 1, cp + 1);
  for (let i = start; i <= end; i++) arr.push(i);
  if (cp < tp - 2) arr.push("…");
  arr.push(tp);
  return arr;
});
</script>

<template>
  <div v-if="totalPages > 1" class="flex items-center justify-between gap-4">
    <p class="text-sm text-gray-500 dark:text-gray-400">
      Total
      <span class="font-semibold text-gray-900 dark:text-white">{{
        total.toLocaleString()
      }}</span>
      item
    </p>
    <div class="flex items-center gap-1">
      <button
        @click="emit('change', currentPage - 1)"
        :disabled="currentPage <= 1"
        class="btn-ghost p-2 rounded-lg disabled:opacity-30"
      >
        <ChevronLeft :size="16" />
      </button>
      <template v-for="p in pages" :key="p">
        <span v-if="p === '…'" class="px-2 text-gray-400">…</span>
        <button
          v-else
          @click="emit('change', p)"
          :class="[
            'w-9 h-9 rounded-lg text-sm font-medium transition-all',
            p === currentPage
              ? 'bg-primary-500 text-white shadow-md'
              : 'text-gray-600 hover:bg-gray-100 dark:text-gray-300 dark:hover:bg-gray-700',
          ]"
        >
          {{ p }}
        </button>
      </template>
      <button
        @click="emit('change', currentPage + 1)"
        :disabled="currentPage >= totalPages"
        class="btn-ghost p-2 rounded-lg disabled:opacity-30"
      >
        <ChevronRight :size="16" />
      </button>
    </div>
  </div>
</template>
