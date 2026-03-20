"""Market endpoints."""

from fastapi import APIRouter
from typing import List

from app.core.database import SessionDep

router = APIRouter(prefix="/market", tags=["market"])


# TODO: Implement logic to get pairs from database
@router.get("/pairs", response_model=List[str])
async def get_pairs(session: SessionDep) -> List[str]:
    """Get all pairs from the database."""
    # TODO: Implement logic to get pairs from database
    return ["BTC/USDT", "ETH/USDT"]
