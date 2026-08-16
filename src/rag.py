from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional


def _normalize(text: str) -> str:
    return text.lower().replace("ё", "е").strip()


class RAGMemory:
    """Keyword FAQ, not embeddings. Longest matching question wins."""

    MIN_QUESTION_LEN = 8

    def __init__(self, knowledge_file: str | Path):
        self.knowledge_file = Path(knowledge_file)
        self.knowledge = self._load_knowledge()

    def _load_knowledge(self) -> List[Dict]:
        if not self.knowledge_file.is_file():
            return []
        with self.knowledge_file.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            return []
        return data

    def find_answer(self, question: str) -> Optional[str]:
        needle = _normalize(question)
        if not needle:
            return None

        best_answer: Optional[str] = None
        best_len = 0
        for item in self.knowledge:
            key = _normalize(str(item.get("question", "")))
            if len(key) < self.MIN_QUESTION_LEN:
                continue
            if key in needle and len(key) > best_len:
                answer = item.get("answer")
                if isinstance(answer, str) and answer.strip():
                    best_answer = answer
                    best_len = len(key)
        return best_answer
