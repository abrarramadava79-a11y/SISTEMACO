<script setup>
import { useDarkModeStore } from "./stores/useUIStore";
const dark = useDarkModeStore();
dark.init();
</script>

<template>
  <RouterView />
</template>
