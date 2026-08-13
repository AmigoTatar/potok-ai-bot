from ollama_bot import OllamaBot

# Создаём бота
bot = OllamaBot(model_name="gemma2:2b")

print("🤖 Тестируем Ollama бота")
print("-" * 50)

# Вопрос 1
response = bot.get_response("Привет! Как дела?")
print(f"👤: Привет! Как дела?")
print(f"🤖: {response}")
print("-" * 50)

# Вопрос 2
response = bot.get_response("Сколько будет 2 + 2?")
print(f"👤: Сколько будет 2 + 2?")
print(f"🤖: {response}")
print("-" * 50)

# Вопрос 3
response = bot.get_response("Что ты умеешь?")
print(f"👤: Что ты умеешь?")
print(f"🤖: {response}")
print("-" * 50)

print("✅ Тест завершён!")