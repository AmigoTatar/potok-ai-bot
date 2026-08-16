import logging

import uvicorn

from src.settings import settings

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    if not settings.service_token:
        raise SystemExit("AI_SERVICE_TOKEN is required")
    uvicorn.run(
        "src.api:app",
        host=settings.host,
        port=settings.port,
        reload=False,
    )
