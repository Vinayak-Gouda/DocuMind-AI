import { ArrowUp, Paperclip } from "lucide-react";
import { useState } from "react";

export default function ChatInput({ disabled, onSend }) {
  const [question, setQuestion] = useState("");

  const submit = async (event) => {
    event.preventDefault();
    const cleanedQuestion = question.trim();
    if (!cleanedQuestion || disabled) return;
    setQuestion("");
    await onSend(cleanedQuestion);
  };

  const handleKeyDown = (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      event.currentTarget.form?.requestSubmit();
    }
  };

  return (
    <form
      onSubmit={submit}
      className="mx-auto w-full max-w-3xl rounded-2xl border border-slate-200 bg-white p-2 shadow-panel focus-within:border-brand-200"
    >
      <textarea
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        onKeyDown={handleKeyDown}
        rows={2}
        maxLength={4000}
        placeholder="Ask anything about your documents…"
        aria-label="Your question"
        className="max-h-36 min-h-[54px] w-full resize-none border-0 bg-transparent px-3 py-2 text-sm leading-6 text-ink outline-none placeholder:text-slate-400 focus:ring-0"
      />
      <div className="flex items-center justify-between px-1 pb-1">
        <span className="inline-flex items-center gap-1.5 px-2 text-xs text-slate-400">
          <Paperclip size={14} />
          Answers are grounded in your PDFs
        </span>
        <button
          type="submit"
          disabled={disabled || !question.trim()}
          className="grid h-9 w-9 place-items-center rounded-xl bg-brand-600 text-white transition hover:bg-brand-700 disabled:cursor-not-allowed disabled:bg-slate-200 disabled:text-slate-400"
          aria-label="Send message"
        >
          <ArrowUp size={18} />
        </button>
      </div>
    </form>
  );
}
