import logging
from decimal import Decimal
from types import MappingProxyType

from app.providers.base import BaseProvider, register
from app.models.domain import TradingPair, Ticker
from app.models.providers import BinanceExchangeResponse, BinanceTickerInfo
from app.core.config import settings

logger: logging.Logger = logging.getLogger(settings.title + "[" + __name__ + "]")


@register
class BinanceProvider(BaseProvider):
    """Binance provider."""

    __name: str = "Binance"
    __base_url: str = "https://api.binance.com/api/v3"
    __ticker_url: str = f"{__base_url}/ticker/bookTicker"
    __pairs_url: str = f"{__base_url}/exchangeInfo"

    @property
    def name(self) -> str:
        """Get provider name."""
        return self.__name

    @property
    def trading_pairs(self) -> MappingProxyType[str, TradingPair]:
        """Get trading pairs list."""
        return self._trading_pairs

    async def load_pairs(self) -> None:
        """Load supported pairs list."""
        logger.info("Getting supported pairs list from Binance")

        response = await self._client.get(
            self.__pairs_url, params={"permissions": '["SPOT"]'}
        )
        response.raise_for_status()
        data: BinanceExchangeResponse = response.json()
        raw_pairs = {}

        for symbol in data["symbols"]:
            pair = TradingPair(base=symbol["baseAsset"], quote=symbol["quoteAsset"])
            raw_pairs[pair.base_key] = pair
            raw_pairs[pair.quote_key] = pair

        self._trading_pairs = MappingProxyType(raw_pairs)

    async def get_ticker(self, pairs: list[TradingPair]) -> dict[TradingPair, Ticker]:
        """Get ticker for a given pairs list."""
        logger.info("Getting ticker for a given pairs list from Binance")
        filtered_pairs = set(
            [pair for pair in pairs if pair.base_key in self._trading_pairs.keys()]
        )

        # bruh
        response = await self._client.get(
            self.__ticker_url,
            params={
                "symbols": f"[{','.join([f'"{pair.base_key}"' for pair in filtered_pairs])}]"
            },
        )
        response.raise_for_status()
        data: list[BinanceTickerInfo] = response.json()
        res = {}
        for item in data:
            for pair in filtered_pairs:
                if item["symbol"] == pair.base_key:
                    res[pair] = Ticker(
                        bid_price=Decimal(item["bidPrice"]),
                        bid_qty=Decimal(item["bidQty"]),
                        ask_price=Decimal(item["askPrice"]),
                        ask_qty=Decimal(item["askQty"]),
                    )
        return res
