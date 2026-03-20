"""Health check endpoints."""

from fastapi import APIRouter
from sqlalchemy import text

from app.core.database import SessionDep

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/")
async def health(session: SessionDep) -> dict:
    """Check if the server is healthy."""
    await session.execute(text("SELECT 1"))
    return {"status": "ok"}
