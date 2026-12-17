from dataclasses import dataclass

from pdf_chatbot.config import Settings
from pdf_chatbot.ollama_client import OllamaClient
from pdf_chatbot.vector_store import RetrievedChunk, VectorStore


@dataclass(frozen=True)
class Answer:
    text: str
    sources: list[RetrievedChunk]


class RagService:
    def __init__(
        self, settings: Settings, ollama: OllamaClient, store: VectorStore
    ) -> None:
        self._settings = settings
        self._ollama = ollama
        self._store = store

    def answer(self, question: str) -> Answer:
        cleaned_question = question.strip()
        if not cleaned_question:
            raise ValueError("Question must not be empty.")

        query_embedding = self._ollama.embed([cleaned_question])[0]
        results = self._store.search(
            query_embedding, self._settings.retrieval_top_k
        )
        sources = [
            result
            for result in results
            if result.distance <= self._settings.max_cosine_distance
        ]
        if not sources:
            return Answer(
                text="I couldn't find that information in the indexed PDFs.",
                sources=[],
            )

        context = "\n\n".join(
            "[Source: {}, page {}]\n{}".format(
                result.source, result.page_number, result.text
            )
            for result in sources
        )
        prompt = (
            "Answer the question using only the document excerpts below. "
            "If the excerpts do not contain the answer, say that the "
            "information is not available in the documents. Do not use "
            "outside knowledge or invent details.\n\n"
            "Document excerpts:\n{}\n\n"
            "Question: {}\n"
            "Answer:"
        ).format(context, cleaned_question)
        return Answer(text=self._ollama.generate(prompt), sources=sources)
