from ollama_bot import OllamaBot

bot = OllamaBot()

print("🤖 Чат с ИИ-помощником (напиши 'выход' или 'пока' для выхода)")
print("-" * 50)

while True:
    user_input = input("👤 Вы: ")
    
    if user_input.lower() in ["выход", "пока", "exit", "quit"]:
        print("🤖 До свидания! 👋")
        break
    
    response = bot.get_response(user_input)
    print(f"🤖 {response}")
    print("-" * 50)