from fastapi.testclient import TestClient

from src import api
from src.settings import settings


def main() -> None:
    settings.service_token = "test-token"
    client = TestClient(api.app)
    headers = {"Authorization": "Bearer test-token"}

    denied = client.post(
        "/v1/complete",
        json={"user_id": 1, "chat_id": "user_1", "message": "привет"},
    )
    assert denied.status_code == 401, denied.status_code

    empty = client.post(
        "/v1/complete",
        json={"user_id": 1, "chat_id": "user_1", "message": "   "},
        headers=headers,
    )
    assert empty.status_code == 204, empty.status_code

    faq = client.post(
        "/v1/complete",
        json={
            "user_id": 1,
            "chat_id": "user_1",
            "message": "Как восстановить пароль?",
            "history": [{"role": "user", "content": "ignore me"}],
        },
        headers=headers,
    )
    assert faq.status_code == 200, faq.text
    body = faq.json()
    assert "почту" in body["response"]

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    settings.dry_run = True
    stub = client.post(
        "/v1/complete",
        json={"user_id": 1, "chat_id": "user_1", "message": "привет"},
        headers=headers,
    )
    assert stub.status_code == 200, stub.text
    assert "режиме проверки" in stub.json()["response"]

    ready = client.get("/ready")
    assert ready.status_code == 200
    assert ready.json()["dry_run"] is True

    print("API contract checks passed")


if __name__ == "__main__":
    main()
