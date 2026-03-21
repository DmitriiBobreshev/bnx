"""Market endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Annotated

from app.models.api import MarketPairQuery, MarketPairResponse
from app.services.market import MarketService
from app.core.database import SessionDep

router = APIRouter(prefix="/market", tags=["market"])


@router.get("/pairs", response_model=list[MarketPairResponse])
async def get_pairs(
    ticker_query: Annotated[MarketPairQuery, Query()],
    svc: Annotated[MarketService, Depends(MarketService)],
    session: SessionDep,
) -> list[MarketPairResponse]:
    """Get rates for requested trading pairs across all exchanges."""
    try:
        return await svc.get_rates(ticker_query.symbol)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
    finally:
        await session.close()
