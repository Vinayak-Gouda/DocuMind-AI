import { BookOpen, Menu, Sparkles } from "lucide-react";
import { useEffect, useRef } from "react";

import ChatInput from "./ChatInput.jsx";
import ChatMessage from "./ChatMessage.jsx";

const suggestions = [
  "Summarize the key points",
  "What skills are mentioned?",
  "What experience is described?",
];

export default function ChatPage({
  messages,
  sending,
  error,
  onAsk,
  onOpenSidebar,
}) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, sending]);

  return (
    <main className="flex min-w-0 flex-1 flex-col bg-[#f7f8fc]">
      <header className="flex h-[68px] shrink-0 items-center justify-between border-b border-slate-200/80 bg-white/80 px-4 backdrop-blur md:px-8">
        <div className="flex items-center gap-3">
          <button
            type="button"
            aria-label="Open navigation"
            onClick={onOpenSidebar}
            className="grid h-9 w-9 place-items-center rounded-lg text-slate-500 hover:bg-slate-100 md:hidden"
          >
            <Menu size={19} />
          </button>
          <div>
            <p className="text-sm font-semibold text-ink">Document assistant</p>
            <p className="hidden text-xs text-muted sm:block">
              Ask questions across your indexed PDFs
            </p>
          </div>
        </div>
        <div className="inline-flex items-center gap-2 rounded-full border border-emerald-100 bg-emerald-50 px-3 py-1.5 text-xs font-medium text-emerald-700">
          <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
          Local and private
        </div>
      </header>

      <section className="flex min-h-0 flex-1 flex-col">
        <div className="flex-1 overflow-y-auto px-4 py-6 md:px-8 md:py-10">
          <div className="mx-auto flex min-h-full w-full max-w-3xl flex-col">
            {messages.length === 0 ? (
              <div className="my-auto flex flex-col items-center py-10 text-center">
                <span className="mb-5 grid h-16 w-16 place-items-center rounded-2xl bg-gradient-to-br from-brand-500 to-indigo-600 text-white shadow-lg shadow-blue-200">
                  <Sparkles size={29} />
                </span>
                <h1 className="text-3xl font-bold tracking-tight text-ink sm:text-4xl">
                  Welcome to DocuMind AI
                </h1>
                <p className="mt-3 max-w-md text-sm leading-6 text-muted sm:text-base">
                  Your intelligent assistant for understanding documents.
                </p>
                <div className="mt-8 flex items-center gap-2 text-xs font-medium uppercase tracking-[0.14em] text-slate-400">
                  <BookOpen size={14} />
                  Start with a question
                </div>
                <div className="mt-4 flex flex-wrap justify-center gap-2">
                  {suggestions.map((suggestion) => (
                    <button
                      key={suggestion}
                      type="button"
                      onClick={() => onAsk(suggestion)}
                      className="rounded-full border border-slate-200 bg-white px-4 py-2 text-sm text-slate-600 shadow-sm transition hover:border-brand-200 hover:text-brand-700"
                    >
                      {suggestion}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              <div className="space-y-7">
                {messages.map((message) => (
                  <ChatMessage key={message.id} message={message} />
                ))}
                {sending && (
                  <div className="flex items-center gap-3 text-sm text-slate-500">
                    <span className="grid h-9 w-9 place-items-center rounded-xl bg-brand-600 text-white">
                      <Sparkles className="animate-pulse" size={17} />
                    </span>
                    <span className="flex items-center gap-1.5">
                      DocuMind is thinking
                      <span className="loading-dots" aria-label="Loading">
                        <i />
                        <i />
                        <i />
                      </span>
                    </span>
                  </div>
                )}
                <div ref={bottomRef} />
              </div>
            )}
          </div>
        </div>

        <div className="shrink-0 px-4 pb-4 pt-2 md:px-8 md:pb-6">
          {error && (
            <p
              role="alert"
              className="mx-auto mb-3 max-w-3xl rounded-xl border border-red-100 bg-red-50 px-4 py-2.5 text-sm text-red-700"
            >
              {error}
            </p>
          )}
          <ChatInput disabled={sending} onSend={onAsk} />
          <p className="mt-3 text-center text-[11px] text-slate-400">
            DocuMind AI can make mistakes. Check important information against the source.
          </p>
        </div>
      </section>
    </main>
  );
}
