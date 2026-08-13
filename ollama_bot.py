import ollama

class OllamaBot:
    def __init__(self, model_name: str = "gemma2:2b"):
        self.model = model_name
        self.history = []  # Здесь будем хранить историю диалога
        
        # Системный промпт — задаём роль
        self.system_prompt = "Ты — дружелюбный русскоязычный ИИ-помощник. Отвечай кратко, по делу, 1-2 предложения."
    
    def get_response(self, user_message: str) -> str:
        # Добавляем сообщение пользователя в историю
        self.history.append(f"Пользователь: {user_message}")
        
        # Ограничиваем историю последними 10 сообщениями
        if len(self.history) > 10:
            self.history = self.history[-10:]
        
        # Формируем полный промпт с историей
        history_text = "\n".join(self.history)
        prompt = f"{self.system_prompt}\n\n{history_text}\nАссистент:"

        response = ollama.generate(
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
        
        # Добавляем ответ бота в историю
        self.history.append(f"Ассистент: {answer}")
        
        return answer
    
    def clear_history(self):
        """Очистить историю диалога"""
        self.history = []