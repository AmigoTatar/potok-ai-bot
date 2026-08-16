from __future__ import annotations

import asyncio
import hmac
import logging
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from src.ollama_bot import OllamaBot
from src.settings import settings

logger = logging.getLogger("potok_ai")
security = HTTPBearer(auto_error=False)

app = FastAPI(title="Potok AI Assistant", docs_url=None, redoc_url=None)
bot = OllamaBot()

_inflight: set[str] = set()
_inflight_lock = asyncio.Lock()


class HistoryTurn(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str = ""


class CompleteRequest(BaseModel):
    user_id: str | int
    chat_id: str
    message: str
    history: list[HistoryTurn] = Field(default_factory=list)


class CompleteResponse(BaseModel):
    response: str


def _token_ok(got: str, expected: str) -> bool:
    if not got or not expected:
        return False
    try:
        return hmac.compare_digest(got, expected)
    except (TypeError, ValueError):
        return False


async def require_service_token(
    creds: HTTPAuthorizationCredentials | None = Depends(security),
) -> None:
    expected = settings.service_token
    if not expected:
        raise HTTPException(status_code=503, detail="service not configured")
    got = creds.credentials if creds else ""
    if not _token_ok(got, expected):
        raise HTTPException(status_code=401, detail="unauthorized")


@app.get("/health")
async def health_check():
    return {"status": "ok", "dry_run": settings.dry_run}


@app.get("/ready")
async def ready_check():
    if settings.dry_run:
        return {"status": "ok", "dry_run": True}
    try:
        await asyncio.wait_for(asyncio.to_thread(bot.client.list), timeout=2)
        return {"status": "ok", "dry_run": False}
    except Exception:
        raise HTTPException(status_code=503, detail="ollama unavailable")


@app.post("/v1/complete")
async def complete_endpoint(
    req: CompleteRequest,
    _: None = Depends(require_service_token),
):
    message = (req.message or "").strip()[: settings.max_message_chars]
    if not message:
        return Response(status_code=204)

    user_key = str(req.user_id)
    async with _inflight_lock:
        if user_key in _inflight:
            raise HTTPException(status_code=429, detail="busy")
        _inflight.add(user_key)

    history = [
        turn.model_dump()
        for turn in req.history[-settings.max_history_turns :]
        if turn.role in ("user", "assistant")
    ]

    try:
        answer = await asyncio.wait_for(
            asyncio.to_thread(bot.complete, message, history),
            timeout=settings.timeout_sec,
        )
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="model timeout")
    except HTTPException:
        raise
    except Exception:
        logger.exception("complete failed user_id=%s chat_id=%s", req.user_id, req.chat_id)
        raise HTTPException(status_code=500, detail="complete failed")
    finally:
        async with _inflight_lock:
            _inflight.discard(user_key)

    if not answer:
        raise HTTPException(status_code=502, detail="empty model response")

    return CompleteResponse(response=answer)
