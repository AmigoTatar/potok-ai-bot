from __future__ import annotations

from typing import Any, Mapping, Sequence

import ollama

from src.rag import RAGMemory
from src.settings import settings

ALLOWED_HISTORY_ROLES = frozenset({"user", "assistant"})

DRY_RUN_REPLY = (
    "Ассистент пока в режиме проверки: отвечают только подсказки из справки Potok. "
    "Полные ответы модели включатся после релиза."
)

SYSTEM_PROMPT = (
    "Ты — ИИ-помощник мессенджера Potok. Отвечай по-русски, кратко, 1–3 предложения. "
    "Помогай с функциями приложения: чаты, группы, каналы, контакты, медиа, настройки. "
    "Не выдумывай функции, которых нет. Если не знаешь — так и скажи. "
    "Не утверждай, что сообщения недоступны серверу: чат с тобой обрабатывается на сервере."
)


class OllamaBot:
    """Stateless completer. Caller passes history; nothing is stored here."""

    def __init__(
        self,
        model_name: str | None = None,
        host: str | None = None,
        knowledge_file=None,
    ):
        self.model = model_name or settings.ollama_model
        self.client = ollama.Client(host=host or settings.ollama_host)
        self.rag = RAGMemory(knowledge_file or settings.knowledge_file)
        self.system_prompt = SYSTEM_PROMPT

    def complete(self, message: str, history: Sequence[Mapping[str, Any]] | None = None) -> str:
        faq = self.rag.find_answer(message)
        if faq:
            return faq
        if settings.dry_run:
            return DRY_RUN_REPLY

        messages: list[dict[str, str]] = [{"role": "system", "content": self.system_prompt}]
        for turn in history or []:
            role = str(turn.get("role", ""))
            content = str(turn.get("content", "")).strip()
            if role not in ALLOWED_HISTORY_ROLES or not content:
                continue
            messages.append(
                {"role": role, "content": content[: settings.max_turn_chars]}
            )
        messages.append({"role": "user", "content": message})

        response = self.client.chat(
            model=self.model,
            messages=messages,
            options={
                "temperature": 0.3,
                "num_predict": 256,
                "top_k": 10,
                "top_p": 0.9,
            },
        )
        answer = (response.get("message") or {}).get("content") or ""
        return str(answer).strip()
