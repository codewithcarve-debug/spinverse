
const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

const handleResponse = async (response, defaultMessage) => {
  const data = await response.json().catch(() => null);

  if (!response.ok) {
    let message = defaultMessage;

    if (typeof data?.detail === "string") {
      message = data.detail;
    } else if (data?.detail) {
      message = JSON.stringify(data.detail);
    } else if (data?.message) {
      message = data.message;
    }

    throw new Error(`${message} (Status: ${response.status})`);
  }

  return data;
};

export const categoryService = {
  async getCategories() {
    const response = await fetch(`${API_URL}/categories/`);
    return handleResponse(response, "Unable to fetch categories.");
  },

  async createCategory(payload) {
    const response = await fetch(`${API_URL}/categories/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    return handleResponse(response, "Unable to create category.");
  },

  async deleteCategory(categoryId) {
    const response = await fetch(`${API_URL}/categories/${categoryId}/`, {
      method: "DELETE",
    });

    return handleResponse(response, "Unable to delete category.");
  },
};
