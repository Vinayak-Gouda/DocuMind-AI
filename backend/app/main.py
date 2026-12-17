from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from ollama import ResponseError

from backend.app.api.routes import chat, documents
from backend.app.core.dependencies import lifespan


def create_app() -> FastAPI:
    app = FastAPI(
        title="DocuMind AI",
        description="Conversational document intelligence using the local RAG pipeline.",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
    app.include_router(chat.router, prefix="/api/chat", tags=["chat"])

    @app.exception_handler(ResponseError)
    async def ollama_error_handler(
        request: Request, error: ResponseError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=503,
            content={"detail": "Ollama request failed: {}".format(error)},
        )

    return app


app = create_app()
