import { apiRequest } from "./api";

export const tripService = {
  createTrip(payload) {
    return apiRequest("/api/trips", {
      method: "POST",
      body: payload,
    });
  },

  listTrips() {
    return apiRequest("/api/trips", {
      method: "GET",
    });
  },

  getTrip(tripId) {
    return apiRequest(`/api/trips/${encodeURIComponent(tripId)}`, {
      method: "GET",
    });
  },

  updateTrip(tripId, payload) {
    return apiRequest(`/api/trips/${encodeURIComponent(tripId)}`, {
      method: "PUT",
      body: payload,
    });
  },

  duplicateTrip(tripId, title) {
    return apiRequest(`/api/trips/${encodeURIComponent(tripId)}/duplicate`, {
      method: "POST",
      body: title ? { title } : {},
    });
  },

  deleteTrip(tripId) {
    return apiRequest(`/api/trips/${encodeURIComponent(tripId)}`, {
      method: "DELETE",
      body: { confirm: true },
    });
  },

  listVersions(tripId) {
    return apiRequest(`/api/trips/${encodeURIComponent(tripId)}/versions`, {
      method: "GET",
    });
  },

  getVersion(tripId, versionId) {
    return apiRequest(
      `/api/trips/${encodeURIComponent(tripId)}/versions/${encodeURIComponent(versionId)}`,
      { method: "GET" }
    );
  },
};
