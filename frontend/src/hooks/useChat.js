import { useCallback, useState } from "react";

import { api, getApiError } from "../services/api.js";

export function useChat() {
  const [messages, setMessages] = useState([]);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");

  const ask = useCallback(async (question) => {
    setMessages((current) => [
      ...current,
      { id: crypto.randomUUID(), role: "user", content: question },
    ]);
    setSending(true);
    setError("");
    try {
      const result = await api.ask(question);
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: result.answer,
          sources: result.sources,
        },
      ]);
    } catch (requestError) {
      setError(getApiError(requestError));
    } finally {
      setSending(false);
    }
  }, []);

  const newChat = useCallback(async () => {
    setError("");
    try {
      await api.clearHistory();
      setMessages([]);
    } catch (requestError) {
      setError(getApiError(requestError));
    }
  }, []);

  return { messages, sending, error, ask, newChat };
}
