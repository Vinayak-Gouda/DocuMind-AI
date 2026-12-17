import tempfile
import unittest
from pathlib import Path

import pymupdf
from fastapi.testclient import TestClient

from backend.app.core.dependencies import AppServices
from backend.app.main import create_app
from backend.app.services.chat_service import ChatService
from backend.app.services.document_service import DocumentService
from pdf_chatbot.config import Settings
from pdf_chatbot.ollama_client import OllamaClient
from pdf_chatbot.rag import RagService
from pdf_chatbot.vector_store import VectorStore


class FakeOllama:
    def embed(self, texts: list[str]) -> list[list[float]]:
        return [[1.0, 0.0] for _ in texts]

    def generate(self, prompt: str) -> str:
        return "The test document contains backend skills."


def create_pdf() -> bytes:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), "This test document describes backend skills.")
    content = document.tobytes()
    document.close()
    return content


class BackendApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        root = Path(self.temporary_directory.name)
        self.settings = Settings(
            ollama_host="http://localhost:11434",
            embedding_model="nomic-embed-text",
            generation_model="llama3.2:3b",
            ollama_num_gpu=0,
            chroma_path=root / "chroma",
            upload_path=root / "uploads",
            collection_name="api_test",
            chunk_size=1000,
            chunk_overlap=100,
            retrieval_top_k=5,
            max_cosine_distance=0.57,
        )
        self.store = VectorStore(
            self.settings.chroma_path, self.settings.collection_name
        )
        self.ollama = FakeOllama()
        rag = RagService(self.settings, self.ollama, self.store)
        app = create_app()
        app.state.services = AppServices(
            documents=DocumentService(self.settings, self.ollama, self.store),
            chat=ChatService(rag),
        )
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()
        self.store.close()
        self.temporary_directory.cleanup()

    def test_upload_list_chat_and_delete(self) -> None:
        self.assertEqual(
            [],
            self.client.get("/api/documents").json()["documents"],
        )
        invalid_upload = self.client.post(
            "/api/documents/upload",
            files={"file": ("notes.pdf", b"not a pdf", "application/pdf")},
        )
        self.assertEqual(400, invalid_upload.status_code)
        malformed_upload = self.client.post(
            "/api/documents/upload",
            files={
                "file": (
                    "broken.pdf",
                    b"%PDF-this is not a readable PDF",
                    "application/pdf",
                )
            },
        )
        self.assertEqual(400, malformed_upload.status_code)

        upload = self.client.post(
            "/api/documents/upload",
            files={
                "file": (
                    "notes.pdf",
                    create_pdf(),
                    "application/pdf",
                )
            },
        )
        self.assertEqual(201, upload.status_code)
        document = upload.json()["document"]
        self.assertEqual("notes.pdf", document["filename"])
        self.assertGreater(document["chunk_count"], 0)

        listed = self.client.get("/api/documents").json()["documents"]
        self.assertEqual([document["id"]], [item["id"] for item in listed])

        chat = self.client.post(
            "/api/chat", json={"question": "What skills are described?"}
        )
        self.assertEqual(200, chat.status_code)
        self.assertEqual(
            "The test document contains backend skills.",
            chat.json()["answer"],
        )
        self.assertEqual("notes.pdf", chat.json()["sources"][0]["filename"])

        history = self.client.delete("/api/chat/history")
        self.assertEqual(200, history.status_code)
        self.assertEqual([], self.client.app.state.services.chat._history)

        deleted = self.client.delete(
            "/api/documents/{}".format(document["id"])
        )
        self.assertEqual(204, deleted.status_code)
        self.assertEqual(
            [],
            self.client.get("/api/documents").json()["documents"],
        )

    def test_swagger_and_openapi_include_api_routes(self) -> None:
        self.assertEqual(200, self.client.get("/docs").status_code)
        schema = self.client.get("/openapi.json").json()
        self.assertIn("/api/documents/upload", schema["paths"])
        self.assertIn("/api/chat/history", schema["paths"])
        cors = self.client.options(
            "/api/chat",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "POST",
            },
        )
        self.assertEqual(
            "http://localhost:5173",
            cors.headers["access-control-allow-origin"],
        )

    def test_chat_validation_and_missing_document_errors(self) -> None:
        empty_question = self.client.post(
            "/api/chat", json={"question": "   "}
        )
        self.assertEqual(422, empty_question.status_code)

        missing_document = self.client.delete(
            "/api/documents/not-a-real-document"
        )
        self.assertEqual(404, missing_document.status_code)


if __name__ == "__main__":
    unittest.main()
