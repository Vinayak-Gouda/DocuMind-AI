from pydantic import BaseModel

from pdf_chatbot.vector_store import StoredDocument


class DocumentResponse(BaseModel):
    id: str
    filename: str
    chunk_count: int
    pages: list[int]

    @classmethod
    def from_stored_document(cls, document: StoredDocument) -> "DocumentResponse":
        return cls(
            id=document.id,
            filename=document.filename,
            chunk_count=document.chunk_count,
            pages=document.pages,
        )


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]


class UploadResponse(BaseModel):
    message: str
    document: DocumentResponse
