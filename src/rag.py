import os
import json
from typing import List, Dict, Optional

class RAGMemory:
    def __init__(self, knowledge_file: str = "data/knowledge.json"):
        self.knowledge_file = knowledge_file
        self.knowledge = self._load_knowledge()
    
    def _load_knowledge(self) -> List[Dict]:
        if os.path.exists(self.knowledge_file):
            with open(self.knowledge_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def _save_knowledge(self):
        os.makedirs(os.path.dirname(self.knowledge_file), exist_ok=True)
        with open(self.knowledge_file, 'w', encoding='utf-8') as f:
            json.dump(self.knowledge, f, ensure_ascii=False, indent=2)
    
    def find_answer(self, question: str) -> Optional[str]:
        """
        Ищет ответ в базе знаний.
        Возвращает ответ, если вопрос содержит ключевые слова.
        """
        question_lower = question.lower()
        
        for item in self.knowledge:
            # Проверяем, содержит ли вопрос фразу из базы
            if item["question"] in question_lower:
                return item["answer"]
        
        return None