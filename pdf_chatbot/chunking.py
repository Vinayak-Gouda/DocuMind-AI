from dataclasses import dataclass

from langchain_text_splitters import RecursiveCharacterTextSplitter

from pdf_chatbot.pdf_loader import PdfPage


@dataclass(frozen=True)
class TextChunk:
    text: str
    source: str
    page_number: int
    chunk_index: int


def split_pages(
    pages: list[PdfPage], chunk_size: int, chunk_overlap: int
) -> list[TextChunk]:
    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")
    if not 0 <= chunk_overlap < chunk_size:
        raise ValueError("Chunk overlap must be smaller than chunk size.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    chunks: list[TextChunk] = []
    for page in pages:
        for chunk_index, text in enumerate(splitter.split_text(page.text)):
            chunks.append(
                TextChunk(
                    text=text,
                    source=page.source,
                    page_number=page.page_number,
                    chunk_index=chunk_index,
                )
            )
    return chunks
