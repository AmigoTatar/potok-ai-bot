import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


def _int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return int(raw)


def _bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


class Settings:
    service_token: str = os.getenv("AI_SERVICE_TOKEN", "")
    ollama_host: str = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "gemma2:2b")
    dry_run: bool = _bool("AI_DRY_RUN", False)
    host: str = os.getenv("HOST", "127.0.0.1")
    port: int = _int("PORT", 8000)
    timeout_sec: float = float(os.getenv("COMPLETE_TIMEOUT_SEC", "20"))
    max_message_chars: int = _int("MAX_MESSAGE_CHARS", 2000)
    max_history_turns: int = _int("MAX_HISTORY_TURNS", 10)
    max_turn_chars: int = _int("MAX_TURN_CHARS", 1000)
    knowledge_file: Path = ROOT / "data" / "knowledge.json"


settings = Settings()
