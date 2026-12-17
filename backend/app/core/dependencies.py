from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import AsyncIterator

from fastapi import FastAPI, Request

from backend.app.services.chat_service import ChatService
from backend.app.services.document_service import DocumentService
from pdf_chatbot.config import Settings
from pdf_chatbot.ollama_client import OllamaClient
from pdf_chatbot.rag import RagService
from pdf_chatbot.vector_store import VectorStore


@dataclass
class AppServices:
    documents: DocumentService
    chat: ChatService


def get_services(request: Request) -> AppServices:
    return request.app.state.services


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = Settings.from_env()
    store = VectorStore(settings.chroma_path, settings.collection_name)
    ollama = OllamaClient(
        host=settings.ollama_host,
        embedding_model=settings.embedding_model,
        generation_model=settings.generation_model,
        num_gpu=settings.ollama_num_gpu,
    )
    rag = RagService(settings, ollama, store)
    app.state.services = AppServices(
        documents=DocumentService(settings, ollama, store),
        chat=ChatService(rag),
    )
    try:
        yield
    finally:
        store.close()
