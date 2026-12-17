import { useRef } from "react";
import {
  FileText,
  MessageSquarePlus,
  Plus,
  Sparkles,
  Trash2,
  Upload,
  X,
} from "lucide-react";

function DocumentRow({ document, onDelete }) {
  return (
    <li className="group flex items-center gap-3 rounded-xl px-3 py-2.5 hover:bg-slate-100">
      <span className="grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-blue-50 text-brand-600">
        <FileText size={17} />
      </span>
      <span className="min-w-0 flex-1">
        <span className="block truncate text-sm font-medium text-ink">
          {document.filename}
        </span>
        <span className="mt-0.5 block text-xs text-muted">
          {document.chunk_count} chunks · {document.pages.length}{" "}
          {document.pages.length === 1 ? "page" : "pages"}
        </span>
      </span>
      <button
        type="button"
        aria-label={`Delete ${document.filename}`}
        title="Delete document"
        onClick={() => onDelete(document)}
        className="grid h-8 w-8 shrink-0 place-items-center rounded-lg text-slate-400 opacity-100 transition hover:bg-red-50 hover:text-red-600 md:opacity-0 md:group-hover:opacity-100"
      >
        <Trash2 size={15} />
      </button>
    </li>
  );
}

export default function Sidebar({
  documents,
  loading,
  uploading,
  uploadProgress,
  error,
  onUpload,
  onDelete,
  onNewChat,
  open,
  onClose,
}) {
  const fileInput = useRef(null);

  const chooseFile = () => fileInput.current?.click();

  const handleFile = async (event) => {
    const file = event.target.files?.[0];
    if (file) {
      await onUpload(file);
    }
    event.target.value = "";
  };

  const handleDelete = (document) => {
    if (window.confirm(`Delete "${document.filename}" and its indexed content?`)) {
      onDelete(document.id);
    }
  };

  return (
    <>
      {open && (
        <button
          type="button"
          aria-label="Close navigation"
          className="fixed inset-0 z-20 bg-slate-950/30 md:hidden"
          onClick={onClose}
        />
      )}
      <aside
        className={`fixed inset-y-0 left-0 z-30 flex w-[286px] flex-col border-r border-slate-200 bg-white transition-transform duration-200 md:static md:z-auto md:translate-x-0 ${
          open ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex items-center justify-between px-5 pb-5 pt-6">
          <div className="flex items-center gap-3">
            <span className="grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br from-brand-500 to-indigo-600 text-white shadow-lg shadow-blue-200">
              <Sparkles size={20} />
            </span>
            <span>
              <span className="block text-base font-bold tracking-tight text-ink">
                DocuMind AI
              </span>
              <span className="block text-xs text-muted">
                Document assistant
              </span>
            </span>
          </div>
          <button
            type="button"
            className="grid h-9 w-9 place-items-center rounded-lg text-slate-500 hover:bg-slate-100 md:hidden"
            aria-label="Close sidebar"
            onClick={onClose}
          >
            <X size={18} />
          </button>
        </div>

        <div className="space-y-2 px-4">
          <button
            type="button"
            onClick={onNewChat}
            className="flex w-full items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-ink shadow-sm transition hover:border-brand-100 hover:bg-brand-50"
          >
            <MessageSquarePlus size={17} className="text-brand-600" />
            New chat
          </button>
          <button
            type="button"
            onClick={chooseFile}
            disabled={uploading}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-brand-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm shadow-blue-200 transition hover:bg-brand-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {uploading ? <Plus size={17} className="animate-spin" /> : <Upload size={17} />}
            {uploading ? `Uploading ${uploadProgress}%` : "Upload PDF"}
          </button>
          <input
            ref={fileInput}
            type="file"
            accept="application/pdf,.pdf"
            className="hidden"
            onChange={handleFile}
          />
          {uploading && (
            <div className="h-1 overflow-hidden rounded-full bg-blue-100">
              <div
                className="h-full rounded-full bg-brand-500 transition-all"
                style={{ width: `${uploadProgress}%` }}
              />
            </div>
          )}
        </div>

        <div className="mt-8 flex min-h-0 flex-1 flex-col px-3">
          <div className="flex items-center justify-between px-2 pb-2">
            <h2 className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-400">
              Your documents
            </h2>
            <span className="rounded-full bg-slate-100 px-2 py-0.5 text-[11px] font-medium text-slate-500">
              {documents.length}
            </span>
          </div>

          {error && (
            <p role="alert" className="mx-2 mb-2 rounded-lg bg-red-50 px-3 py-2 text-xs text-red-700">
              {error}
            </p>
          )}

          <ul className="min-h-0 flex-1 space-y-1 overflow-y-auto">
            {loading ? (
              <li className="px-3 py-4 text-sm text-muted">Loading documents…</li>
            ) : documents.length ? (
              documents.map((document) => (
                <DocumentRow
                  key={document.id}
                  document={document}
                  onDelete={handleDelete}
                />
              ))
            ) : (
              <li className="mx-2 rounded-xl border border-dashed border-slate-200 px-4 py-5 text-center">
                <FileText className="mx-auto mb-2 text-slate-300" size={22} />
                <p className="text-sm font-medium text-slate-600">No documents yet</p>
                <p className="mt-1 text-xs leading-5 text-muted">
                  Upload a PDF to start asking questions.
                </p>
              </li>
            )}
          </ul>
        </div>

        <div className="border-t border-slate-100 px-5 py-4">
          <p className="text-xs leading-5 text-muted">
            Your documents stay on this device and are indexed locally.
          </p>
        </div>
      </aside>
    </>
  );
}
