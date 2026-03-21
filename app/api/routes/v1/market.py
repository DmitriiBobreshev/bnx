"""Market endpoints."""

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from typing import Annotated

from app.models.api import MarketPairQuery, MarketPairResponse
from app.models.db import PolledPairCreate
from app.services.market import MarketService
from app.services.poller import PollerService
from app.providers import get_all_providers
from app.core.database import SessionDep

router = APIRouter(prefix="/market", tags=["market"])


def get_market_service() -> MarketService:
    return MarketService(providers=get_all_providers())


def get_poller_service(session: SessionDep) -> PollerService:
    return PollerService(session=session, providers=get_all_providers())


@router.get("/pairs", response_model=list[MarketPairResponse])
async def get_pairs(
    ticker_query: Annotated[MarketPairQuery, Query()],
    svc: Annotated[MarketService, Depends(get_market_service)],
    poller: Annotated[PollerService, Depends(get_poller_service)],
    background_tasks: BackgroundTasks,
) -> list[MarketPairResponse]:
    """Get rates for requested trading pairs across all exchanges."""
    try:
        response = await svc.get_rates(ticker_query.symbol)
        pairs = [
            PolledPairCreate(symbol=pair.symbol, base=pair.base, quote=pair.quote)
            for pair in response
        ]
        background_tasks.add_task(
            poller.add_polling_pair,
            pairs,
        )

        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
