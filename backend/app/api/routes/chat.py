from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status

from backend.app.core.dependencies import AppServices, get_services
from backend.app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ChatSource,
    MessageResponse,
)


router = APIRouter()


@router.post("", response_model=ChatResponse)
def ask_question(
    request: ChatRequest,
    services: AppServices = Depends(get_services),
) -> ChatResponse:
    try:
        answer = services.chat.ask(request.question)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        ) from error

    sources: dict[tuple[str, int], ChatSource] = {}
    for source in answer.sources:
        key = (source.source, source.page_number)
        sources.setdefault(
            key,
            ChatSource(
                filename=Path(source.source).name,
                page_number=source.page_number,
            ),
        )
    return ChatResponse(answer=answer.text, sources=list(sources.values()))


@router.delete("/history", response_model=MessageResponse)
def clear_chat_history(
    services: AppServices = Depends(get_services),
) -> MessageResponse:
    services.chat.clear_history()
    return MessageResponse(message="Chat history cleared.")
