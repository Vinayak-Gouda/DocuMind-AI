import { Bot, FileText, UserRound } from "lucide-react";

export default function ChatMessage({ message }) {
  const isUser = message.role === "user";
  return (
    <article className={`flex gap-3 ${isUser ? "flex-row-reverse" : ""}`}>
      <span
        className={`grid h-9 w-9 shrink-0 place-items-center rounded-xl ${
          isUser
            ? "bg-slate-200 text-slate-600"
            : "bg-gradient-to-br from-brand-500 to-indigo-600 text-white"
        }`}
      >
        {isUser ? <UserRound size={17} /> : <Bot size={18} />}
      </span>
      <div className={`max-w-[min(82%,720px)] ${isUser ? "text-right" : ""}`}>
        <p className="mb-1.5 px-1 text-xs font-semibold text-slate-500">
          {isUser ? "You" : "DocuMind AI"}
        </p>
        <div
          className={`inline-block rounded-2xl px-4 py-3 text-left text-sm leading-7 ${
            isUser
              ? "rounded-tr-md bg-brand-600 text-white"
              : "rounded-tl-md border border-slate-200 bg-white text-slate-700 shadow-sm"
          }`}
        >
          <p className="whitespace-pre-wrap">{message.content}</p>
        </div>
        {!isUser && message.sources?.length > 0 && (
          <div className="mt-2 flex flex-wrap gap-2">
            {message.sources.map((source, index) => (
              <span
                key={`${source.filename}-${source.page_number}-${index}`}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs text-slate-500"
              >
                <FileText size={13} className="text-brand-500" />
                {source.filename}, p. {source.page_number}
              </span>
            ))}
          </div>
        )}
      </div>
    </article>
  );
}
