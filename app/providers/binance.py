import logging
from decimal import Decimal
from app.providers.base import BaseProvider, register
from app.models.domain.traiding_pair import TradingPair
from app.models.domain.ticker import Ticker
from app.core.config import settings

logger: logging.Logger = logging.getLogger(settings.title + "[" + __name__ + "]")


@register
class BinanceProvider(BaseProvider):
    """Binance provider."""

    __base_url: str = "https://api.binance.com/api/v3"
    __ticker_url: str = f"{__base_url}/ticker/bookTicker"
    __pairs_url: str = f"{__base_url}/exchangeInfo"
    __trading_pairs: list[TradingPair] = []

    @property
    def trading_pairs(self) -> list[TradingPair]:
        """Get trading pairs list."""
        return self.__trading_pairs

    async def get_pairs(self) -> list[TradingPair]:
        """Get supported pairs list."""
        logger.info("Getting supported pairs list from Binance")
        return [
            TradingPair(base="BTC", quote="USDT"),
            TradingPair(base="ETH", quote="USDT"),
        ]

    async def get_ticker(self, pairs: list[TradingPair]) -> list[Ticker]:
        """Get ticker for a given pairs list."""
        logger.info("Getting ticker for a given pairs list from Binance")
        return [
            Ticker(
                bid_price=Decimal("10000"),
                bid_qty=Decimal("0.01"),
                ask_price=Decimal("10001"),
                ask_qty=Decimal("0.01"),
            )
        ]
