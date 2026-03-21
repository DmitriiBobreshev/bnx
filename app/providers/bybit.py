import logging
from decimal import Decimal
from types import MappingProxyType
from app.providers.base import BaseProvider, register
from app.models.domain import TradingPair, Ticker
from app.models.providers import BybitExchangeResponse, BybitTickerResponse
from app.core.config import settings

logger: logging.Logger = logging.getLogger(settings.title + "[" + __name__ + "]")


@register
class BybitProvider(BaseProvider):
    """Bybit provider."""

    __name: str = "Bybit"
    __base_url: str = "https://api.bybit.com/v5"
    __ticker_url: str = f"{__base_url}/market/tickers"
    __pairs_url: str = f"{__base_url}/market/instruments-info"

    @property
    def name(self) -> str:
        """Get provider name."""
        return self.__name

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

    async def get_ticker(self, pairs: list[TradingPair]) -> dict[TradingPair, Ticker]:
        """Get ticker for a given pairs list."""
        logger.info("Getting ticker for a given pairs list from Bybit")
        response = await self._client.get(
            self.__ticker_url, params={"category": "spot"}
        )
        response.raise_for_status()
        data: BybitTickerResponse = response.json()
        res = {}
        for item in data["result"]["list"]:
            for pair in set(pairs):
                if item["symbol"] == pair.base_key:
                    res[pair] = Ticker(
                        bid_price=Decimal(item["bid1Price"]),
                        bid_qty=Decimal(item["bid1Size"]),
                        ask_price=Decimal(item["ask1Price"]),
                        ask_qty=Decimal(item["ask1Size"]),
                    )
        return res
