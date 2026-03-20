"""API router."""

from fastapi import APIRouter

from app.api.routes.v1 import market
from app.api.routes import health
from app.core.config import settings

api_router = APIRouter()

api_router_v1 = APIRouter(prefix=settings.api_v1_str)
api_router_v1.include_router(market.router)

api_router.include_router(api_router_v1)
api_router.include_router(health.router)
