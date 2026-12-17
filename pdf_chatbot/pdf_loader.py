from dataclasses import dataclass
from pathlib import Path

import pymupdf


@dataclass(frozen=True)
class PdfPage:
    text: str
    source: str
    page_number: int


def load_pdf(path: Path) -> list[PdfPage]:
    if not path.is_file():
        raise FileNotFoundError("PDF file does not exist: {}".format(path))
    if path.suffix.lower() != ".pdf":
        raise ValueError("Expected a PDF file: {}".format(path))

    pages: list[PdfPage] = []
    with pymupdf.open(path) as document:
        for page_index, page in enumerate(document):
            text = page.get_text("text").strip()
            if text:
                pages.append(
                    PdfPage(
                        text=text,
                        source=str(path.resolve()),
                        page_number=page_index + 1,
                    )
                )
    return pages
