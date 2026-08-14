from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from ollama_bot import OllamaBot

app = FastAPI(title="Potok AI Assistant")

# Инициализируем бота ОДИН РАЗ при старте
bot = OllamaBot(model_name="gemma2:2b")

class MessageRequest(BaseModel):
    user_id: str
    message: str

class MessageResponse(BaseModel):
    user_id: str
    response: str

@app.post("/chat", response_model=MessageResponse)
async def chat_endpoint(req: MessageRequest):
    """
    Эндпоинт для общения с ИИ-помощником.
    Принимает сообщение от пользователя, возвращает ответ.
    """
    try:
        # Получаем ответ от бота
        answer = bot.get_response(req.message)
        
        return MessageResponse(
            user_id=req.user_id,
            response=answer
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "ok", "model": bot.model}

@app.post("/chat/clear")
async def clear_history(req: MessageRequest):
    """
    Очистить историю диалога для пользователя.
    """
    bot.clear_history()
    return {"status": "ok", "message": "История очищена"}

# Для запуска: uvicorn src.api:app --reload --host 0.0.0.0 --port 8000