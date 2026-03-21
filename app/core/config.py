"""Application settings (overridable via environment variables).

All settings can be overridden with ``BARONEX_`` prefixed env vars,
e.g. ``BARONEX_POLL_INTERVAL=30``.  See ``.env.example`` for reference.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    title: str = "BaronEx"
    http_timeout: float = 5.0
    log_level: str = "INFO"
    database_url: str = "postgresql+asyncpg://baronex:baronex@localhost:5432/baronex"
    market_poll_interval: float = 10.0
    pairs_refresh_interval: float = 600.0
    api_v1_str: str = "/v1"

    model_config = {"extra": "ignore"}


# Module-level singleton — imported everywhere as ``from app.core.config import settings``.
settings = Settings()
