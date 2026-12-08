import { apiRequest } from "./api";

export const userService = {
  getProfile() {
    return apiRequest("/api/user/profile", { method: "GET" });
  },

  updateProfile(payload) {
    return apiRequest("/api/user/profile", {
      method: "PUT",
      body: payload,
    });
  },

  getHistory(limit = 50) {
    return apiRequest(`/api/user/history?limit=${encodeURIComponent(limit)}`, {
      method: "GET",
    });
  },
};
