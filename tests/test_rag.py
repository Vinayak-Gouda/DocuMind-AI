import unittest
from pathlib import Path

from pdf_chatbot.config import Settings
from pdf_chatbot.rag import RagService
from pdf_chatbot.vector_store import RetrievedChunk


class FakeOllama:
    def __init__(self) -> None:
        self.generated_prompt = None

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [[0.1, 0.2] for _ in texts]

    def generate(self, prompt: str) -> str:
        self.generated_prompt = prompt
        return "The document says to submit the form by Friday."


class FakeStore:
    def __init__(self, chunks: list[RetrievedChunk]) -> None:
        self.chunks = chunks

    def search(self, query_embedding: list[float], top_k: int) -> list[RetrievedChunk]:
        return self.chunks[:top_k]


def make_settings(max_cosine_distance: float = 0.4) -> Settings:
    return Settings(
        ollama_host="http://localhost:11434",
        embedding_model="nomic-embed-text",
        generation_model="llama3.2:3b",
        ollama_num_gpu=None,
        chroma_path=Path("data/chroma"),
        upload_path=Path("data/uploads"),
        collection_name="test",
        chunk_size=1000,
        chunk_overlap=150,
        retrieval_top_k=5,
        max_cosine_distance=max_cosine_distance,
    )


class RagServiceTests(unittest.TestCase):
    def test_irrelevant_results_return_not_found_without_generation(self) -> None:
        ollama = FakeOllama()
        store = FakeStore(
            [
                RetrievedChunk(
                    text="Unrelated content",
                    source="manual.pdf",
                    page_number=1,
                    distance=0.8,
                )
            ]
        )

        answer = RagService(make_settings(), ollama, store).answer("Question?")

        self.assertIn("couldn't find", answer.text)
        self.assertEqual([], answer.sources)
        self.assertIsNone(ollama.generated_prompt)

    def test_relevant_context_is_sent_to_generator_and_cited(self) -> None:
        ollama = FakeOllama()
        chunk = RetrievedChunk(
            text="Submit the form by Friday.",
            source="manual.pdf",
            page_number=3,
            distance=0.2,
        )
        service = RagService(make_settings(), ollama, FakeStore([chunk]))

        answer = service.answer("When is the form due?")

        self.assertEqual("The document says to submit the form by Friday.", answer.text)
        self.assertIn("Submit the form by Friday.", ollama.generated_prompt)
        self.assertEqual([chunk], answer.sources)

    def test_empty_question_is_rejected(self) -> None:
        service = RagService(make_settings(), FakeOllama(), FakeStore([]))

        with self.assertRaisesRegex(ValueError, "must not be empty"):
            service.answer("  ")


if __name__ == "__main__":
    unittest.main()
