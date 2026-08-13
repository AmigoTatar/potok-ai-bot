import os
from dotenv import load_dotenv
from src.deepseek_bot import DeepSeekBot

# Загружаем переменные из .env
load_dotenv()

# Берём API-ключ
api_key = os.getenv("DEEPSEEK_API_KEY")

if not api_key:
    print("❌ ОШИБКА: API-ключ не найден! Проверь файл .env")
    exit()

# Создаём бота
bot = DeepSeekBot(api_key)

print("🤖 Тестируем DeepSeek бота")
print("-" * 50)

# Вопрос 1
response = bot.get_response("Привет! Как дела?")
print(f"👤: Привет! Как дела?")
print(f"🤖: {response}")
print("-" * 50)

# Вопрос 2
response = bot.get_response("Сколько будет 123 + 456?")
print(f"👤: Сколько будет 123 + 456?")
print(f"🤖: {response}")
print("-" * 50)

# Вопрос 3 (проверка контекста)
response = bot.get_response("А теперь умножь результат на 2")
print(f"👤: А теперь умножь результат на 2")
print(f"🤖: {response}")
print("-" * 50)

print("✅ Тест завершён!")