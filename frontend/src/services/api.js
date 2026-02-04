const API_BASE_URL =
  import.meta.env.VITE_API_URL || "http://localhost:8000/api";

export const api = {
  // Posts
  async getPosts(params = {}) {
    const query = new URLSearchParams(params).toString();
    const response = await fetch(`${API_BASE_URL}/posts?${query}`);
    return response.json();
  },

  async getPost(postId) {
    const response = await fetch(`${API_BASE_URL}/posts/${postId}`);
    return response.json();
  },

  async searchPosts(query) {
    const response = await fetch(
      `${API_BASE_URL}/posts/search/caption?q=${encodeURIComponent(query)}`,
    );
    return response.json();
  },

  // Images
  async getImages(params = {}) {
    const query = new URLSearchParams(params).toString();
    const response = await fetch(`${API_BASE_URL}/images?${query}`);
    return response.json();
  },

  async getImagesWithoutUrl() {
    const response = await fetch(`${API_BASE_URL}/images/without-url`);
    return response.json();
  },

  // Products
  async getProducts(params = {}) {
    const query = new URLSearchParams(params).toString();
    const response = await fetch(`${API_BASE_URL}/products?${query}`);
    return response.json();
  },

  async getProductsByPlatform(platform) {
    const response = await fetch(
      `${API_BASE_URL}/products/platform/${platform}`,
    );
    return response.json();
  },

  async getProductStats() {
    const response = await fetch(`${API_BASE_URL}/products/stats`);
    return response.json();
  },

  // Stats
  async getStats() {
    const response = await fetch("http://localhost:8000/api/stats");
    return response.json();
  },
};
