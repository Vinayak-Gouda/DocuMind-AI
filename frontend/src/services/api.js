import axios from "axios";

const client = axios.create({
  baseURL: "/api",
  timeout: 120000,
});

export function getApiError(error) {
  return (
    error.response?.data?.detail ||
    error.message ||
    "Something went wrong. Please try again."
  );
}

export const api = {
  async listDocuments() {
    const response = await client.get("/documents");
    return response.data;
  },

  async uploadDocument(file, onProgress) {
    const body = new FormData();
    body.append("file", file);
    const response = await client.post("/documents/upload", body, {
      onUploadProgress: (event) => {
        if (event.total) {
          onProgress(Math.round((event.loaded / event.total) * 100));
        }
      },
    });
    return response.data;
  },

  async deleteDocument(documentId) {
    await client.delete(`/documents/${documentId}`);
  },

  async ask(question) {
    const response = await client.post("/chat", { question });
    return response.data;
  },

  async clearHistory() {
    await client.delete("/chat/history");
  },
};
