from src.rag import RAGMemory
from src.settings import settings


def main() -> None:
    rag = RAGMemory(settings.knowledge_file)
    cases = [
        ("как восстановить пароль", True),
        ("Подскажи, как восстановить пароль в Potok?", True),
        ("как работает поиск", True),
        ("как приготовить борщ", False),
        ("", False),
    ]
    failed = 0
    for text, expect_hit in cases:
        hit = rag.find_answer(text)
        ok = (hit is not None) == expect_hit
        status = "ok" if ok else "FAIL"
        print(f"{status}: {text!r} -> {bool(hit)}")
        if not ok:
            failed += 1
    if failed:
        raise SystemExit(f"{failed} FAQ checks failed")
    print("FAQ checks passed")


if __name__ == "__main__":
    main()
