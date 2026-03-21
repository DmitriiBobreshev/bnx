import logging

from app.providers.base import BaseProvider, register
from app.models.domain.traiding_pair import TradingPair
from app.models.domain.ticker import Ticker
from app.core.config import settings

logger: logging.Logger = logging.getLogger(settings.title + "[" + __name__ + "]")


@register
class BybitProvider(BaseProvider):
    """Bybit provider."""

    name: str = "bybit"

    base_url: str = "https://api.bybit.com/v5"
    ticker_url: str = f"{base_url}/market/tickers"
    pairs_url: str = f"{base_url}/market/symbols"

    async def get_pairs(self) -> list[TradingPair]:
        """Get supported pairs list."""
        logger.info("Getting supported pairs list from Bybit")
        return [
            TradingPair(base="BTC", quote="USDT"),
            TradingPair(base="ETH", quote="USDT"),
        ]

    async def get_ticker(self, pairs: list[TradingPair]) -> list[Ticker]:
        """Get ticker for a given pairs list."""
        logger.info("Getting ticker for a given pairs list from Bybit")
        return [
            Ticker(bid_price=10000, bid_qty=0.01, ask_price=10001, ask_qty=0.01)
            for pair in pairs
        ]
