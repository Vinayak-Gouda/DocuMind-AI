from pathlib import Path

from pdf_chatbot.chunking import split_pages
from pdf_chatbot.config import Settings
from pdf_chatbot.ollama_client import OllamaClient
from pdf_chatbot.pdf_loader import load_pdf
from pdf_chatbot.vector_store import VectorStore


class PdfProcessingError(ValueError):
    """Raised when a PDF cannot be read or contains no extractable text."""


def index_pdf(
    pdf_path: Path, settings: Settings, ollama: OllamaClient, store: VectorStore
) -> int:
    try:
        pages = load_pdf(pdf_path)
    except RuntimeError as error:
        raise PdfProcessingError(
            "Could not read PDF file: {}".format(pdf_path.name)
        ) from error

    source = str(pdf_path.resolve())
    chunks = split_pages(pages, settings.chunk_size, settings.chunk_overlap)
    if not chunks:
        store.replace_source(source, [], [])
        return 0

    embeddings = ollama.embed([chunk.text for chunk in chunks])
    store.replace_source(source, chunks, embeddings)
    return len(chunks)
