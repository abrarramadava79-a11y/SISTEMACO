<script setup>
import AppToast from "../components/AppToast.vue";
import AppNavbar from "../components/AppNavbar.vue";
</script>

<template>
  <div class="min-h-screen">
    <AppNavbar />
    <RouterView v-slot="{ Component }">
      <Transition name="page" mode="out-in">
        <component :is="Component" :key="$route.fullPath" />
      </Transition>
    </RouterView>
    <AppToast />
  </div>
</template>
