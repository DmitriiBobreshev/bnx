from fastapi import FastAPI

from app.api.main import api_router
from app.providers import discover_providers

app = FastAPI(
    title="BaronEx",
    description="Crypto exchange rate aggregator (testing purposes only)",
    version="0.1.0",
)

app.include_router(api_router, prefix="/api")

discover_providers()
