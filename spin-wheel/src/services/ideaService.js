
const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

const getToken = () => localStorage.getItem("spinverse-token");

export const ideaService = {
  async getIdeas() {
    const token = getToken();

    const response = await fetch(`${API_URL}/ideas/`, {
      method: "GET",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    const data = await response.json().catch(() => []);

    if (!response.ok) {
      throw new Error(data.detail || "Unable to fetch ideas.");
    }

    return Array.isArray(data) ? data : data.ideas || data.items || [];
  },

  async createIdea(ideaData) {
    const token = getToken();

    if (!token) {
      throw new Error("Please login to share an idea.");
    }

    const response = await fetch(`${API_URL}/ideas/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(ideaData),
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(data.detail || "Unable to submit your idea.");
    }

    return data;
  },

  async updateCompleted(ideaId, completed) {
    const token = localStorage.getItem("spinverse-token");
    if (!token) {
      throw new Error("Please login to share an idea.");
    }

    const response = await fetch(
      `${API_URL}/ideas/${ideaId}/completed?completed=${completed}`,
      {
        method: "PATCH",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(data.detail || "Unable to update idea.");
    }

    return data;
  },
};


