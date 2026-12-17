import { useCallback, useEffect, useState } from "react";

import { api, getApiError } from "../services/api.js";

export function useDocuments() {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [error, setError] = useState("");

  const refresh = useCallback(async () => {
    setError("");
    try {
      const result = await api.listDocuments();
      setDocuments(result.documents);
      return result.documents;
    } catch (requestError) {
      setError(getApiError(requestError));
      throw requestError;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh().catch(() => {});
  }, [refresh]);

  const upload = useCallback(
    async (file) => {
      if (!file || !file.name.toLowerCase().endsWith(".pdf")) {
        setError("Choose a PDF file to upload.");
        return null;
      }

      setUploading(true);
      setUploadProgress(0);
      setError("");
      try {
        const result = await api.uploadDocument(file, setUploadProgress);
        await refresh();
        return result.document;
      } catch (requestError) {
        setError(getApiError(requestError));
        return null;
      } finally {
        setUploading(false);
        setUploadProgress(0);
      }
    },
    [refresh],
  );

  const remove = useCallback(
    async (documentId) => {
      setError("");
      try {
        await api.deleteDocument(documentId);
        await refresh();
      } catch (requestError) {
        setError(getApiError(requestError));
      }
    },
    [refresh],
  );

  return {
    documents,
    loading,
    uploading,
    uploadProgress,
    error,
    upload,
    remove,
  };
}
