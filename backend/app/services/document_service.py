import uuid
from pathlib import Path
from typing import BinaryIO

import pymupdf
from ollama import ResponseError

from pdf_chatbot.config import Settings
from pdf_chatbot.ingestion import PdfProcessingError, index_pdf
from pdf_chatbot.ollama_client import OllamaClient
from pdf_chatbot.vector_store import StoredDocument, VectorStore


class InvalidPdfError(ValueError):
    """Raised when an uploaded file is not a readable, text-based PDF."""


class DocumentNotFoundError(LookupError):
    """Raised when a requested document id is not in the vector store."""


class DocumentService:
    def __init__(
        self, settings: Settings, ollama: OllamaClient, store: VectorStore
    ) -> None:
        self._settings = settings
        self._ollama = ollama
        self._store = store

    def list_documents(self) -> list[StoredDocument]:
        return self._store.list_documents()

    def upload_pdf(
        self, filename: str | None, file_stream: BinaryIO
    ) -> StoredDocument:
        if not filename or Path(filename).suffix.lower() != ".pdf":
            raise InvalidPdfError("Upload a file with a .pdf extension.")

        safe_filename = filename.replace("\\", "/").rsplit("/", 1)[-1]
        if safe_filename in ("", ".", ".."):
            raise InvalidPdfError("The uploaded PDF must have a valid filename.")

        file_stream.seek(0)
        pdf_content = file_stream.read()
        if b"%PDF-" not in pdf_content[:1024]:
            raise InvalidPdfError("The uploaded file is not a valid PDF.")

        try:
            with pymupdf.open(stream=pdf_content, filetype="pdf") as document:
                if document.needs_pass:
                    raise InvalidPdfError(
                        "Password-protected PDFs are not supported."
                    )
        except RuntimeError as error:
            raise InvalidPdfError("The uploaded file is not a readable PDF.") from error

        upload_directory = self._settings.upload_path / uuid.uuid4().hex
        upload_directory.mkdir(parents=True, exist_ok=False)
        destination = upload_directory / safe_filename
        destination.write_bytes(pdf_content)

        try:
            chunk_count = index_pdf(
                destination, self._settings, self._ollama, self._store
            )
        except PdfProcessingError as error:
            self._remove_uploaded_file(destination)
            raise InvalidPdfError(str(error)) from error
        except (ResponseError, RuntimeError, ValueError):
            self._remove_uploaded_file(destination)
            raise

        if not chunk_count:
            self._remove_uploaded_file(destination)
            raise InvalidPdfError(
                "The PDF has no extractable text. Scanned PDFs need OCR."
            )

        document = self._store.get_document_by_source(str(destination.resolve()))
        if document is None:
            raise RuntimeError("Indexed PDF was not found in ChromaDB.")
        return document

    def delete_document(self, document_id: str) -> None:
        document = self._store.get_document(document_id)
        if document is None:
            raise DocumentNotFoundError("Document not found.")

        if not self._store.delete_source(document.source):
            raise DocumentNotFoundError("Document was already removed.")
        self._remove_uploaded_file(Path(document.source))

    def _remove_uploaded_file(self, path: Path) -> None:
        upload_root = self._settings.upload_path.resolve()
        resolved_path = path.resolve()
        try:
            resolved_path.relative_to(upload_root)
        except ValueError:
            return

        if resolved_path.is_file():
            resolved_path.unlink()
        try:
            resolved_path.parent.rmdir()
        except FileNotFoundError:
            pass
