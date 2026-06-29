/**
 * API helper — handles CSRF tokens and fetch wrappers for all endpoints.
 */

function getCsrfToken() {
  const match = document.cookie.match(/csrftoken=([^;]+)/);
  return match ? match[1] : "";
}

async function apiFetch(url, options = {}) {
  const defaults = {
    credentials: "same-origin",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": getCsrfToken(),
    },
  };

  const response = await fetch(url, { ...defaults, ...options, headers: { ...defaults.headers, ...options.headers } });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Something went wrong." }));
    throw new Error(error.detail || `Request failed (${response.status})`);
  }

  if (response.status === 204) return null;
  return response.json();
}

const API = {
  getMailboxStatus: () => apiFetch("/api/mailbox/status/"),
  openMailbox: () => apiFetch("/api/mailbox/open/", { method: "POST" }),
  toggleFavorite: (id) => apiFetch(`/api/letters/${id}/favorite/`, { method: "POST" }),
  getMemoryBook: () => apiFetch("/api/memory-book/"),

  // Admin
  adminLogin: (username, password) =>
    apiFetch("/api/admin/login/", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    }),
  adminLogout: () => apiFetch("/api/admin/logout/", { method: "POST" }),
  adminMe: () => apiFetch("/api/admin/me/"),
  adminDashboard: () => apiFetch("/api/admin/dashboard/"),
  getCategories: () => apiFetch("/api/admin/letters/categories/"),
  getLetters: () => apiFetch("/api/admin/letters/"),
  createLetter: (data) =>
    apiFetch("/api/admin/letters/", { method: "POST", body: JSON.stringify(data) }),
  updateLetter: (id, data) =>
    apiFetch(`/api/admin/letters/${id}/`, { method: "PUT", body: JSON.stringify(data) }),
  deleteLetter: (id) =>
    apiFetch(`/api/admin/letters/${id}/`, { method: "DELETE" }),
};
