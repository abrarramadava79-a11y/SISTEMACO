<script setup>
defineProps({
  count: { type: Number, default: 6 },
  type: { type: String, default: "card" }, // 'card' | 'row' | 'text'
});
</script>

<template>
  <!-- Card Skeleton (for recommendation grid) -->
  <template v-if="type === 'card'">
    <div v-for="i in count" :key="i" class="card overflow-hidden">
      <div class="skeleton h-36 rounded-none" />
      <div class="p-4 space-y-3">
        <div class="skeleton h-4 w-3/4 rounded" />
        <div class="skeleton h-3 w-1/2 rounded" />
        <div class="flex gap-2">
          <div class="skeleton h-5 w-16 rounded-full" />
          <div class="skeleton h-5 w-20 rounded-full" />
        </div>
        <div class="skeleton h-2 w-full rounded-full" />
      </div>
    </div>
  </template>

  <!-- Row Skeleton (for list) -->
  <template v-else-if="type === 'row'">
    <div v-for="i in count" :key="i" class="card p-4 flex items-center gap-4">
      <div class="skeleton w-12 h-12 rounded-xl flex-shrink-0" />
      <div class="flex-1 space-y-2">
        <div class="skeleton h-4 w-2/3 rounded" />
        <div class="skeleton h-3 w-1/3 rounded" />
      </div>
      <div class="skeleton h-6 w-16 rounded-full" />
    </div>
  </template>

  <!-- Text Skeleton -->
  <template v-else>
    <div v-for="i in count" :key="i" class="space-y-2">
      <div
        class="skeleton h-4 rounded"
        :style="{ width: `${70 + (i % 3) * 10}%` }"
      />
    </div>
  </template>
</template>
