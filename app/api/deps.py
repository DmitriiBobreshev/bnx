"""Dependency factories for FastAPI DI."""

from typing import Annotated

from fastapi import Depends

from app.core.database import SessionDep
from app.providers import ProvidersDep
from app.services.market import MarketService
from app.services.poller import PollerService


def _get_market_service(providers: ProvidersDep) -> MarketService:
    return MarketService(providers=providers)


def _get_poller_service(
    session: SessionDep,
    market_service: Annotated[MarketService, Depends(_get_market_service)],
) -> PollerService:
    return PollerService(session=session, market_service=market_service)


MarketServiceDep = Annotated[MarketService, Depends(_get_market_service)]
PollerServiceDep = Annotated[PollerService, Depends(_get_poller_service)]
