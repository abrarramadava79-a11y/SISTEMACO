<script setup>
import { computed } from "vue";
import { useRouter } from "vue-router";
import {
  getDeptColor,
  getDeptEmoji,
  getFakePrice,
  getStarRating,
  getInitials,
} from "../utils/helpers";
import { Heart, Star, ShoppingCart, Eye, ShoppingBag } from "@lucide/vue";

// =====================================================================
// DEFINISI PROPERTI KOMPONEN (PROPS)
// =====================================================================
/**
 * Mendefinisikan kontrak data yang diterima dari komponen induk (LandingPage.vue).
 * Objek 'item' merepresentasikan entitas produk tunggal yang telah diproses
 * melalui tahapan evaluasi Sistem Rekomendasi atau hasil kueri database.
 */
const props = defineProps({
  item: { type: Object, required: true },
  index: { type: Number, default: 0 },
});

// =====================================================================
// FUNGSI UTILITAS LOKAL
// =====================================================================
/**
 * Fungsi untuk memformat probabilitas skor rekomendasi ke dalam format persentase yang ramah pengguna.
 * Skor asli bernilai [0.0 - 1.0], dan akan direpresentasikan dalam skala 0% - 100%.
 */
const emit = defineEmits(["click"]);

const color = computed(() => getDeptColor(props.item.department));
const emoji = computed(() => getDeptEmoji(props.item.department));
const price = computed(() => getFakePrice(props.item.product_id));
const stars = computed(() =>
  parseFloat(getStarRating(props.item.recommendation_score || 0)),
);
const initials = computed(() => getInitials(props.item.product_name));
const isRepeat = computed(() => props.item.is_repeat_item === 1);
const isTop3 = computed(() => props.item.rank_position <= 3);
const delay = computed(() => `${Math.min(props.index * 40, 300)}ms`);
const fullStars = computed(() => Math.floor(stars.value));
const hasHalf = computed(() => stars.value - fullStars.value >= 0.5);
const reviewCount = computed(
  () => ((props.item.product_id * 17 + 50) % 950) + 50,
);

const router = useRouter();

function addToCart() {
  const storedUserId = localStorage.getItem("user_id");
  const parsedId = parseInt(storedUserId, 10);
  if (!storedUserId || isNaN(parsedId) || parsedId <= 0) {
    router.push("/auth");
    return;
  }
  // Optional: add actual add to cart logic or show toast
  alert("Berhasil ditambahkan ke keranjang!");
}
</script>

<template>
  <div
    class="bg-white dark:bg-gray-800 rounded-2xl overflow-hidden border border-gray-100 dark:border-gray-700 hover:shadow-xl hover:-translate-y-1 hover:border-primary-200 dark:hover:border-primary-700 transition-all duration-300 cursor-pointer group animate-fade-in flex flex-col"
    :style="{ animationDelay: delay, animationFillMode: 'both' }"
    @click="emit('click', item)"
  >
    <!-- Product Image Area -->
    <div
      :class="`relative bg-gradient-to-br ${color} h-44 flex items-center justify-center overflow-hidden`"
    >
      <!-- Wishlist -->
      <button
        @click.stop
        class="absolute top-3 right-3 w-8 h-8 rounded-full bg-white/90 dark:bg-gray-800/90 flex items-center justify-center shadow-sm hover:bg-red-50 dark:hover:bg-red-900/30 transition-all group/heart"
      >
        <Heart
          :size="14"
          class="text-gray-400 group-hover/heart:text-red-500 transition-colors"
        />
      </button>

      <!-- Rank Badge (#Rekomendasi 1-20) -->
      <div
        v-if="item.rank_position"
        class="absolute top-3 left-3 flex flex-col gap-1 items-start z-10"
      >
        <span
          class="bg-gradient-to-r from-primary-600 to-orange-500 text-white text-[10px] font-black tracking-wider uppercase px-2.5 py-1 rounded-full shadow-md flex items-center gap-0.5"
        >
          ✨ #Rekomendasi {{ item.rank_position }}
        </span>
        <span
          v-if="isTop3"
          class="bg-amber-400 text-amber-900 text-[9px] font-extrabold px-2 py-0.5 rounded-full shadow"
        >
          {{
            ["🏆 Terlaris", "🔥 Populer", "⭐ Pilihan"][item.rank_position - 1]
          }}
        </span>
      </div>

      <!-- Product Icon / Avatar -->
      <div class="flex flex-col items-center gap-2">
        <ShoppingBag
          :size="48"
          class="text-white drop-shadow-lg group-hover:scale-110 transition-transform duration-300"
        />
        <div
          class="text-white/60 text-xs font-medium bg-black/20 px-2 py-0.5 rounded-full"
        >
          {{ item.department }}
        </div>
      </div>

      <!-- Repeat Badge -->
      <div v-if="isRepeat" class="absolute bottom-3 left-3">
        <span
          class="bg-white/90 dark:bg-gray-800/90 text-primary-600 dark:text-primary-400 text-xs font-semibold px-2.5 py-1 rounded-full shadow"
        >
          ♻️ Favorit
        </span>
      </div>

      <!-- Sale Badge -->
      <div v-if="item.product_id % 5 === 0" class="absolute bottom-3 right-3">
        <span
          class="bg-red-500 text-white text-xs font-bold px-2 py-0.5 rounded-full"
          >PROMO</span
        >
      </div>
    </div>

    <!-- Product Info -->
    <div class="p-4 flex-1 flex flex-col gap-2">
      <!-- Name -->
      <h3
        class="font-semibold text-gray-900 dark:text-white text-sm leading-snug line-clamp-2 group-hover:text-primary-600 dark:group-hover:text-primary-400 transition-colors min-h-[2.5rem]"
      >
        {{ item.product_name }}
      </h3>

      <!-- Category Tag -->
      <p class="text-xs text-gray-400 dark:text-gray-500 capitalize">
        {{ item.aisle }}
      </p>

      <!-- Star Rating -->
      <div class="flex items-center gap-1.5">
        <div class="flex items-center gap-0.5">
          <Star
            v-for="i in fullStars"
            :key="`f${i}`"
            :size="12"
            class="text-amber-400 fill-amber-400"
          />
          <Star
            v-if="hasHalf"
            :size="12"
            class="text-amber-400 fill-amber-200"
          />
          <Star
            v-for="i in 5 - fullStars - (hasHalf ? 1 : 0)"
            :key="`e${i}`"
            :size="12"
            class="text-gray-200 dark:text-gray-600"
          />
        </div>
        <span class="text-xs text-gray-500 dark:text-gray-400"
          >{{ stars.toFixed(1) }} ({{ reviewCount.toLocaleString() }})</span
        >
      </div>

      <!-- Price -->
      <div class="flex items-baseline gap-2 mt-auto pt-1">
        <span
          class="font-bold text-primary-600 dark:text-primary-400 text-base"
        >
          Rp {{ price }}
        </span>
        <span
          v-if="item.product_id % 5 === 0"
          class="text-xs text-gray-400 line-through"
        >
          Rp
          {{
            Math.floor(parseInt(price.replace(/\./g, "")) * 1.2).toLocaleString(
              "id-ID",
            )
          }}
        </span>
      </div>

      <!-- Action Buttons -->
      <div class="flex gap-2 mt-2">
        <button
          @click.stop="emit('click', item)"
          class="flex-1 flex items-center justify-center gap-1.5 py-2 rounded-xl border-2 border-primary-500 text-primary-600 dark:text-primary-400 dark:border-primary-500 text-xs font-semibold hover:bg-primary-50 dark:hover:bg-primary-900/30 transition-all"
        >
          <Eye :size="12" /> Detail
        </button>
        <button
          @click.stop="addToCart"
          class="flex-1 flex items-center justify-center gap-1.5 py-2 rounded-xl bg-primary-500 hover:bg-primary-600 text-white text-xs font-semibold transition-all shadow-sm hover:shadow-md"
        >
          <ShoppingCart :size="12" /> Keranjang
        </button>
      </div>
    </div>
  </div>
</template>
