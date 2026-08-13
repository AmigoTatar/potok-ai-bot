import ollama

class OllamaBot:
    def __init__(self, model_name: str = "gemma2:2b"):
        self.model = model_name
        self.history = []
    
    def get_response(self, user_message: str) -> str:
        prompt = f"""Ты — русскоязычный ИИ-помощник.
Отвечай кратко: 1-2 предложения.
Всегда отвечай на русском языке.

Вопрос: {user_message}
Ответ:"""

        response = ollama.generate(
            model=self.model,
            prompt=prompt,
            options={
                "temperature": 0.3,
                "num_predict": 100,
                "top_k": 10,
                "top_p": 0.9
            }
        )
        
        return response['response'].strip()