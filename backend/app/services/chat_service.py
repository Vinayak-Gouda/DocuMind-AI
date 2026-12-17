from dataclasses import dataclass

from pdf_chatbot.rag import Answer, RagService


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


class ChatService:
    def __init__(self, rag: RagService) -> None:
        self._rag = rag
        self._history: list[ChatMessage] = []

    def ask(self, question: str) -> Answer:
        answer = self._rag.answer(question)
        self._history.extend(
            [
                ChatMessage(role="user", content=question),
                ChatMessage(role="assistant", content=answer.text),
            ]
        )
        return answer

    def clear_history(self) -> None:
        self._history.clear()
