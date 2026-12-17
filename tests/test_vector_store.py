import tempfile
import unittest
from pathlib import Path

from pdf_chatbot.chunking import TextChunk
from pdf_chatbot.vector_store import VectorStore


class VectorStoreTests(unittest.TestCase):
    def test_replacing_a_source_updates_and_removes_old_chunks(self) -> None:
        source = str(Path("manual.pdf").resolve())
        with tempfile.TemporaryDirectory() as temporary_directory:
            store = VectorStore(Path(temporary_directory), "test")
            try:
                original = TextChunk(
                    text="Original passage",
                    source=source,
                    page_number=1,
                    chunk_index=0,
                )
                store.replace_source(source, [original], [[1.0, 0.0]])

                updated = TextChunk(
                    text="Updated passage",
                    source=source,
                    page_number=1,
                    chunk_index=0,
                )
                store.replace_source(source, [updated], [[0.0, 1.0]])

                results = store.search([0.0, 1.0], top_k=5)
                self.assertEqual(
                    ["Updated passage"], [item.text for item in results]
                )

                store.replace_source(source, [], [])
                self.assertEqual([], store.search([0.0, 1.0], top_k=5))
            finally:
                store.close()


if __name__ == "__main__":
    unittest.main()
