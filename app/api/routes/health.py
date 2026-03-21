"""Health check endpoints."""

from fastapi import APIRouter
from pydantic import BaseModel, Field
from sqlalchemy import text

from app.core.database import SessionDep

router = APIRouter(prefix="/health", tags=["health"])


class HealthResponse(BaseModel):
    status: str = Field(..., examples=["ok"])


@router.get("/")
async def health(session: SessionDep) -> HealthResponse:
    """Check if the server is healthy."""
    await session.execute(text("SELECT 1"))
    return HealthResponse(status="ok")
