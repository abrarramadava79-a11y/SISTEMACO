import { defineStore } from "pinia";
import { ref } from "vue";

export const useToastStore = defineStore("toast", () => {
  const toasts = ref([]);

  function add(message, type = "info", duration = 3500) {
    const id = Date.now() + Math.random();
    toasts.value.push({ id, message, type });
    setTimeout(() => remove(id), duration);
    return id;
  }

  function remove(id) {
    const idx = toasts.value.findIndex((t) => t.id === id);
    if (idx !== -1) toasts.value.splice(idx, 1);
  }

  const success = (msg) => add(msg, "success");
  const error = (msg) => add(msg, "error");
  const info = (msg) => add(msg, "info");
  const warning = (msg) => add(msg, "warning");

  return { toasts, add, remove, success, error, info, warning };
});

export const useDarkModeStore = defineStore("darkMode", () => {
  const isDark = ref(localStorage.getItem("darkMode") === "true");

  function toggle() {
    isDark.value = !isDark.value;
    localStorage.setItem("darkMode", isDark.value);
    document.documentElement.classList.toggle("dark", isDark.value);
  }

  function init() {
    document.documentElement.classList.toggle("dark", isDark.value);
  }

  return { isDark, toggle, init };
});
