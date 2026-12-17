import tempfile
import unittest
from pathlib import Path

import pymupdf

from pdf_chatbot.chunking import split_pages
from pdf_chatbot.pdf_loader import load_pdf


class PdfPipelineTests(unittest.TestCase):
    def test_extracts_text_and_preserves_page_metadata_in_chunks(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            pdf_path = Path(temporary_directory) / "notes.pdf"
            document = pymupdf.open()
            page = document.new_page()
            page.insert_text((72, 72), "A short note about local document search.")
            document.save(pdf_path)
            document.close()

            pages = load_pdf(pdf_path)
            chunks = split_pages(pages, chunk_size=20, chunk_overlap=2)

        self.assertEqual(1, len(pages))
        self.assertEqual(1, pages[0].page_number)
        self.assertIn("local document search", pages[0].text)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(chunk.source == str(pdf_path.resolve()) for chunk in chunks))
        self.assertTrue(all(chunk.page_number == 1 for chunk in chunks))


if __name__ == "__main__":
    unittest.main()
