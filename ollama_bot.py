import ollama
from src.rag import RAGMemory

class OllamaBot:
    def __init__(self, model_name: str = "gemma2:2b"):
        self.model = model_name
        self.history = []
        self.rag = RAGMemory()  # Подключаем базу знаний
        self.system_prompt = "Ты — дружелюбный русскоязычный ИИ-помощник для мессенджера Potok. Отвечай кратко, по делу, 1-2 предложения."
        self.client = ollama.Client(host='http://localhost:11434')
    
    def get_response(self, user_message: str) -> str:
        # 1. Сначала проверяем RAG (базу знаний)
        rag_answer = self.rag.find_answer(user_message)
        if rag_answer:
            return rag_answer
        
        # 2. Если в RAG нет — генерируем ответ как обычно
        self.history.append(f"Пользователь: {user_message}")
        if len(self.history) > 10:
            self.history = self.history[-10:]
        
        history_text = "\n".join(self.history)
        prompt = f"{self.system_prompt}\n\nИстория диалога:\n{history_text}\nАссистент:"

        try:
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                options={
                    "temperature": 0.3,
                    "num_predict": 128,
                    "top_k": 10,
                    "top_p": 0.9
                }
            )
            answer = response['response'].strip()
            self.history.append(f"Ассистент: {answer}")
            return answer
        except Exception as e:
            return f"Ошибка: {str(e)}"
    
    def clear_history(self):
        self.history = []