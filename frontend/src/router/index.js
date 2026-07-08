import { createRouter, createWebHistory } from "vue-router";

const routes = [
  {
    path: "/",
    component: () => import("../layouts/LandingLayout.vue"),
    children: [
      {
        path: "",
        name: "Landing",
        component: () => import("../pages/LandingPage.vue"),
      },
    ],
  },
  {
    path: "/",
    component: () => import("../layouts/DefaultLayout.vue"),
    children: [
      {
        path: "search",
        name: "Search",
        component: () => import("../pages/SearchPage.vue"),
      },
      {
        path: "recommendations/:userId",
        name: "Recommendations",
        component: () => import("../pages/RecommendationsPage.vue"),
      },
      {
        path: "history",
        name: "History",
        component: () => import("../pages/HistoryPage.vue"),
      },
      {
        path: "history/:userId",
        name: "HistoryUser",
        component: () => import("../pages/HistoryPage.vue"),
      },
      {
        path: "products/:productId",
        name: "ProductDetail",
        component: () => import("../pages/ProductDetailPage.vue"),
      },
      {
        path: "auth",
        name: "Auth",
        component: () => import("../pages/AuthPage.vue"),
      },
    ],
  },
  {
    path: "/:pathMatch(.*)*",
    name: "NotFound",
    component: () => import("../pages/NotFoundPage.vue"),
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0, behavior: "smooth" }),
});

export default router;
