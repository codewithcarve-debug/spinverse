
const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

const getToken = () => localStorage.getItem("spinverse-token");

export const conversationService = {
  async getConversation(ideaId) {
    const token = getToken();

    const response = await fetch(
      `${API_URL}/ai-users/conversations/${ideaId}`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(data.detail || "Unable to fetch conversation.");
    }

    return data;
  },

  async sendMessage(conversationData) {
    const token = getToken();

    if (!token) {
      throw new Error("Please login to continue conversation.");
    }

    const response = await fetch(`${API_URL}/ai-users/conversations`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        // Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(conversationData),
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(data.detail || "Unable to send message.");
    }

    return data;
  },
};
