import logging
from decimal import Decimal
from types import MappingProxyType
from app.models.providers.bybit import BybitExchangeResponse
from app.providers.base import BaseProvider, register
from app.models.domain.traiding_pair import TradingPair
from app.models.domain.ticker import Ticker
from app.core.config import settings

logger: logging.Logger = logging.getLogger(settings.title + "[" + __name__ + "]")


@register
class BybitProvider(BaseProvider):
    """Bybit provider."""

    __base_url: str = "https://api.bybit.com/v5"
    __ticker_url: str = f"{__base_url}/market/tickers"
    __pairs_url: str = f"{__base_url}/market/instruments-info"

    @property
    def trading_pairs(self) -> MappingProxyType[str, TradingPair]:
        """Get trading pairs dictionary."""
        return self._trading_pairs

    async def load_pairs(self) -> None:
        """Load supported pairs dictionary."""
        logger.info("Getting supported pairs list from Bybit")
        response = await self._client.get(self.__pairs_url, params={"category": "spot"})
        response.raise_for_status()
        data: BybitExchangeResponse = response.json()
        raw_pairs = {}
        for item in data["result"]["list"]:
            pair = TradingPair(base=item["baseCoin"], quote=item["quoteCoin"])
            raw_pairs[pair.base_key] = pair
            raw_pairs[pair.quote_key] = pair

        self._trading_pairs = MappingProxyType(raw_pairs)

    async def get_ticker(self, pairs: list[TradingPair]) -> list[Ticker]:
        """Get ticker for a given pairs list."""
        logger.info("Getting ticker for a given pairs list from Bybit")
        return [
            Ticker(
                bid_price=Decimal("10000"),
                bid_qty=Decimal("0.01"),
                ask_price=Decimal("10001"),
                ask_qty=Decimal("0.01"),
            )
        ]
