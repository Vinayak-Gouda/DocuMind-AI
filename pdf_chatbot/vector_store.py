import hashlib
import os
from dataclasses import dataclass
from pathlib import Path

import chromadb

from pdf_chatbot.chunking import TextChunk


@dataclass(frozen=True)
class RetrievedChunk:
    text: str
    source: str
    page_number: int
    distance: float


@dataclass(frozen=True)
class StoredDocument:
    id: str
    source: str
    filename: str
    chunk_count: int
    pages: list[int]


class VectorStore:
    def __init__(self, path: Path, collection_name: str) -> None:
        path.mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(path=str(path))
        self._collection = self._client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def close(self) -> None:
        self._client.close()

    def replace_source(
        self,
        source: str,
        chunks: list[TextChunk],
        embeddings: list[list[float]],
    ) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError("Each text chunk must have one embedding.")
        if any(chunk.source != source for chunk in chunks):
            raise ValueError("All chunks must belong to the source being replaced.")

        ids = [
            hashlib.sha256(
                "{}:{}:{}".format(
                    chunk.source,
                    chunk.page_number,
                    chunk.chunk_index,
                ).encode("utf-8")
            ).hexdigest()
            for chunk in chunks
        ]
        existing_ids = set(
            self._collection.get(
                where={"source": source}, include=["metadatas"]
            )["ids"]
        )
        if chunks:
            self._collection.upsert(
                ids=ids,
                documents=[chunk.text for chunk in chunks],
                metadatas=[
                    {
                        "source": chunk.source,
                        "page_number": chunk.page_number,
                        "chunk_index": chunk.chunk_index,
                    }
                    for chunk in chunks
                ],
                embeddings=embeddings,
            )
        stale_ids = existing_ids.difference(ids)
        if stale_ids:
            self._collection.delete(ids=list(stale_ids))

    def list_documents(self) -> list[StoredDocument]:
        metadata_rows = self._collection.get(include=["metadatas"])["metadatas"]
        chunk_counts: dict[str, int] = {}
        pages_by_source: dict[str, set[int]] = {}
        for metadata in metadata_rows or []:
            source = str(metadata["source"])
            chunk_counts[source] = chunk_counts.get(source, 0) + 1
            pages_by_source.setdefault(source, set()).add(
                int(metadata["page_number"])
            )

        documents = [
            StoredDocument(
                id=self._document_id(source),
                source=source,
                filename=Path(source).name,
                chunk_count=chunk_count,
                pages=sorted(pages_by_source[source]),
            )
            for source, chunk_count in chunk_counts.items()
        ]
        return sorted(documents, key=lambda document: document.filename.casefold())

    def get_document(self, document_id: str) -> StoredDocument | None:
        return next(
            (document for document in self.list_documents() if document.id == document_id),
            None,
        )

    def get_document_by_source(self, source: str) -> StoredDocument | None:
        return self.get_document(self._document_id(source))

    def delete_source(self, source: str) -> bool:
        ids = self._collection.get(
            where={"source": source}, include=["metadatas"]
        )["ids"]
        if not ids:
            return False
        self._collection.delete(ids=ids)
        return True

    def search(
        self, query_embedding: list[float], top_k: int
    ) -> list[RetrievedChunk]:
        result = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )
        documents = result["documents"][0] or []
        metadatas = result["metadatas"][0] or []
        distances = result["distances"][0] or []

        return [
            RetrievedChunk(
                text=text,
                source=str(metadata["source"]),
                page_number=int(metadata["page_number"]),
                distance=float(distance),
            )
            for text, metadata, distance in zip(
                documents, metadatas, distances
            )
        ]

    @staticmethod
    def _document_id(source: str) -> str:
        normalized_source = os.path.normcase(str(Path(source).resolve()))
        return hashlib.sha256(normalized_source.encode("utf-8")).hexdigest()
