from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI

from app.api.main import api_router
from app.core.config import settings
import httpx

from app.providers import load_exchange_providers, get_all_providers

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s %(levelname)-8s %(name)s | %(message)s",
    force=True,
)

logger: logging.Logger = logging.getLogger(settings.title + "[" + __name__ + "]")


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with httpx.AsyncClient(timeout=settings.http_timeout) as client:
        await load_exchange_providers(client)
        for provider in get_all_providers():
            logger.info("Provider=%s", type(provider).__name__)
            logger.info("Pairs=%s", len(provider.trading_pairs))
    yield
    # Clean up here
    await client.aclose()


app = FastAPI(
    title=settings.title,
    description="Crypto exchange rate aggregator (testing purposes only)",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(api_router, prefix="/api")
