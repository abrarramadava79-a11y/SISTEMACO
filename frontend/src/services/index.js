import api from "./api";

export const recommendationService = {
  /** GET /recommendations/{user_id}?skip=&limit= */
  getByUser: (userId, params = {}) =>
    api.get(`/recommendations/${userId}`, { params }).then((r) => r.data),
};

export const userService = {
  /** GET /users?skip=&limit= */
  getAll: (params = {}) => api.get("/users", { params }).then((r) => r.data),
  /** GET /users/{user_id} */
  getById: (userId) => api.get(`/users/${userId}`).then((r) => r.data),
};

export const productService = {
  /** GET /products?skip=&limit= */
  getAll: (params = {}) => api.get("/products", { params }).then((r) => r.data),
  /** GET /products/{product_id} */
  getById: (productId) => api.get(`/products/${productId}`).then((r) => r.data),
};
