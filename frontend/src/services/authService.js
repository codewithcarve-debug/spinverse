
const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

export const authService = {
  async register(userData) {
    const response = await fetch(`${API_URL}/users/register`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(userData),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Registration failed");
    }

    return data;
  },

  async login(credentials) {
    const response = await fetch(`${API_URL}/users/login`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(credentials),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Login failed");
    }

    localStorage.setItem("spinverse-token", data.access_token);
    localStorage.setItem("spinverse-user", JSON.stringify(data.user));

    return data;
  },

  async getProfile() {
    const token = localStorage.getItem("spinverse-token");

    const response = await fetch(`${API_URL}/users/me`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to fetch profile");
    }

    localStorage.setItem("spinverse-user", JSON.stringify(data));

    return data;
  },

  logout() {
    localStorage.removeItem("spinverse-token");
    localStorage.removeItem("spinverse-user");
  },
};
