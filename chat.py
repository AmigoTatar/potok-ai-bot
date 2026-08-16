from src.ollama_bot import OllamaBot

bot = OllamaBot()

print("Чат с Potok Assistant ('выход' чтобы закончить)")
print("-" * 50)

history: list[dict[str, str]] = []

while True:
    user_input = input("Вы: ").strip()
    if user_input.lower() in ["выход", "пока", "exit", "quit"]:
        print("До свидания.")
        break
    if not user_input:
        continue
    try:
        response = bot.complete(user_input, history)
    except Exception:
        print("Модель недоступна.")
        continue
    print(f"Бот: {response}")
    print("-" * 50)
    history.append({"role": "user", "content": user_input})
    history.append({"role": "assistant", "content": response})
    history = history[-10:]
