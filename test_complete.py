"""Local smoke for POST /v1/complete. Needs a running server and .env token."""

import json
import sys
import urllib.error
import urllib.request

from dotenv import load_dotenv

from src.settings import ROOT, settings

load_dotenv(ROOT / ".env")


def main() -> None:
    token = settings.service_token
    if not token or token == "change-me":
        print("Set AI_SERVICE_TOKEN in .env first")
        sys.exit(1)

    url = f"http://{settings.host}:{settings.port}/v1/complete"
    payload = {
        "user_id": 1,
        "chat_id": "user_1",
        "message": "Как восстановить пароль?",
        "history": [],
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as resp:
            body = resp.read().decode("utf-8")
            print(resp.status, body)
    except urllib.error.HTTPError as exc:
        print(exc.code, exc.read().decode("utf-8", errors="replace"))
        sys.exit(1)
    except urllib.error.URLError:
        print(f"Server is not running at {url}")
        sys.exit(1)


if __name__ == "__main__":
    main()
