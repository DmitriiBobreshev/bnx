from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI

from app.api.main import api_router
from app.core.config import settings
import httpx

from app.core.database import get_session
from app.providers import load_exchange_providers, get_all_providers, reload_all_pairs
from app.services import MarketService, PollerService
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

scheduler = AsyncIOScheduler()

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s %(levelname)-8s %(name)s | %(message)s",
    force=True,
)

logger: logging.Logger = logging.getLogger(settings.title + "[" + __name__ + "]")


async def scheduled_poll_tick() -> None:
    """Wrapper for PollerService.poll_tick — creates a session outside FastAPI DI."""
    async for session in get_session():
        poller_service = PollerService(
            session=session, market_service=MarketService(providers=get_all_providers())
        )
        await poller_service.poll_tick()


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with httpx.AsyncClient(timeout=settings.http_timeout) as client:
        # Register providers and load pairs
        await load_exchange_providers(client)

        # Poll market every market_poll_interval seconds to collect historical data
        scheduler.add_job(
            scheduled_poll_tick,
            IntervalTrigger(seconds=int(settings.market_poll_interval)),
            name="poll_tick",
        )

        # Reload all pairs every pairs_refresh_interval seconds to get new pairs from providers
        scheduler.add_job(
            reload_all_pairs,
            IntervalTrigger(seconds=int(settings.pairs_refresh_interval)),
            name=f"{reload_all_pairs.__name__}",
        )

        # Start scheduler
        scheduler.start()

        yield
        # Clean up here
        scheduler.shutdown()


app = FastAPI(
    title=settings.title,
    description="Crypto exchange rate aggregator (testing purposes only)",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(api_router, prefix="/api")
