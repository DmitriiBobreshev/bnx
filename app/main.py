import logging

from fastapi import FastAPI

from app.api.main import api_router
from app.core.config import settings
from app.providers import discover_providers

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s %(levelname)-8s %(name)s | %(message)s",
    force=True,
)

app = FastAPI(
    title=settings.title,
    description="Crypto exchange rate aggregator (testing purposes only)",
    version="0.1.0",
)

app.include_router(api_router, prefix="/api")

discover_providers()
