import os
from openai import OpenAI

class DeepSeekBot:
    def __init__(self, api_key: str):
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com/v1"
        )
        
        # Системный промпт — задаём роль бота
        self.system_prompt = """Ты — умный ИИ-помощник для мессенджера.
Отвечай кратко и по делу.
Если нужно посчитать — делай это чётко.
Если не знаешь — скажи честно.
Будь дружелюбным.
Отвечай на русском языке."""

        self.messages = [
            {"role": "system", "content": self.system_prompt}
        ]

    def get_response(self, user_message: str) -> str:
        # Добавляем сообщение пользователя
        self.messages.append({"role": "user", "content": user_message})

        # Запрос к DeepSeek
        response = self.client.chat.completions.create(
            model="deepseek-chat",
            messages=self.messages,
            temperature=0.7,
            max_tokens=500
        )

        answer = response.choices[0].message.content

        # Сохраняем ответ в историю
        self.messages.append({"role": "assistant", "content": answer})

        return answer