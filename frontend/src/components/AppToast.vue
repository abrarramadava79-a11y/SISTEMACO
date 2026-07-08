<script setup>
import { TransitionGroup } from "vue";
import { useToastStore } from "../stores/useUIStore";
import { CheckCircle, XCircle, Info, AlertTriangle, X } from "@lucide/vue";

const toast = useToastStore();

const icons = {
  success: CheckCircle,
  error: XCircle,
  info: Info,
  warning: AlertTriangle,
};
const styles = {
  success:
    "bg-emerald-50 border-emerald-200 text-emerald-800 dark:bg-emerald-900/30 dark:border-emerald-700 dark:text-emerald-300",
  error:
    "bg-red-50 border-red-200 text-red-800 dark:bg-red-900/30 dark:border-red-700 dark:text-red-300",
  info: "bg-blue-50 border-blue-200 text-blue-800 dark:bg-blue-900/30 dark:border-blue-700 dark:text-blue-300",
  warning:
    "bg-amber-50 border-amber-200 text-amber-800 dark:bg-amber-900/30 dark:border-amber-700 dark:text-amber-300",
};
</script>

<template>
  <Teleport to="body">
    <div
      class="fixed bottom-6 right-4 z-[200] flex flex-col gap-2 pointer-events-none w-80"
    >
      <TransitionGroup name="toast">
        <div
          v-for="t in toast.toasts"
          :key="t.id"
          :class="[
            'pointer-events-auto flex items-start gap-3 p-4 rounded-2xl border shadow-lg backdrop-blur-sm',
            styles[t.type],
          ]"
        >
          <component
            :is="icons[t.type]"
            :size="18"
            class="flex-shrink-0 mt-0.5"
          />
          <p class="flex-1 text-sm font-medium">{{ t.message }}</p>
          <button
            @click="toast.remove(t.id)"
            class="opacity-60 hover:opacity-100 transition-opacity"
          >
            <X :size="14" />
          </button>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<style scoped>
.toast-enter-active {
  animation: slideLeft 0.3s ease-out;
}
.toast-leave-active {
  transition: all 0.25s ease-in;
}
.toast-leave-to {
  opacity: 0;
  transform: translateX(100%);
}
</style>
