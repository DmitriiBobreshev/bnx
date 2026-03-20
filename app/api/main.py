from fastapi import APIRouter

from app.api.routes import market, health

api_router = APIRouter()
api_router.include_router(market.router)
api_router.include_router(health.router)