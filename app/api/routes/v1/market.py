"""Market endpoints."""

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query
from typing import Annotated

from app.models.api import MarketPairQuery, MarketPairResponse
from app.models.db import PolledPairCreate
from app.api.deps import MarketServiceDep, PollerServiceDep

router = APIRouter(prefix="/market", tags=["market"])


@router.get("/pairs", response_model=list[MarketPairResponse])
async def get_pairs(
    ticker_query: Annotated[MarketPairQuery, Query()],
    svc: MarketServiceDep,
    poller: PollerServiceDep,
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
