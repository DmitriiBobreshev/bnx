"""Market service — orchestrates providers to fetch rates."""

import asyncio
import logging
from decimal import Decimal
from app.core.config import settings
from app.models.api.market import ExchangeRate, MarketPairResponse
from app.models.domain import Ticker, TradingPair
from app.providers import ProvidersDep, BaseProvider

logger = logging.getLogger(settings.title + "[" + __name__ + "]")


class MarketService:
    """Market service — orchestrates providers to fetch rates."""

    def __init__(self, providers: ProvidersDep) -> None:
        self._providers = providers

    def _get_pairs(
        self, symbols: list[str], provider: BaseProvider
    ) -> list[TradingPair]:
        normalized = [TradingPair.normalize(s) for s in symbols]

        pairs: list[TradingPair] = []
        for symbol in normalized:
            if symbol in provider.trading_pairs:
                pairs.append(provider.trading_pairs[symbol])
        return pairs

    async def _get_ticker(
        self, provider: BaseProvider, symbols: list[str]
    ) -> dict[TradingPair, Ticker]:
        try:
            pairs = self._get_pairs(symbols, provider)
            return await provider.get_ticker(pairs)
        except Exception:
            logger.exception("Failed to fetch ticker from %s", provider.name)
            return {}

    async def _fetch_all(
        self, symbols: list[str]
    ) -> dict[TradingPair, dict[str, Ticker]]:
        tasks = [
            asyncio.create_task(self._get_ticker(p, symbols)) for p in self._providers
        ]
        results: list[dict[TradingPair, Ticker]] = await asyncio.gather(*tasks)

        pair_data: dict[TradingPair, dict[str, Ticker]] = {}
        for provider, result in zip(self._providers, results):
            for pair, ticker in result.items():
                pair_data.setdefault(pair, {})[provider.name] = ticker
        return pair_data

    def calculate_mid(self, ticker: Ticker) -> Decimal:
        return Decimal((ticker.bid_price + ticker.ask_price) / 2)

    def _build_response(
        self, pair: TradingPair, source_tickers: dict[str, Ticker]
    ) -> MarketPairResponse:
        rates: list[ExchangeRate] = []
        for source, ticker in source_tickers.items():
            mid = self.calculate_mid(ticker)
            rates.append(
                ExchangeRate(
                    source=source,
                    mid=str(mid),
                    bid=str(ticker.bid_price),
                    ask=str(ticker.ask_price),
                )
            )

        top_bid = (
            max(source_tickers, key=lambda s: source_tickers[s].bid_price)
            if source_tickers
            else None
        )
        top_ask = (
            min(source_tickers, key=lambda s: source_tickers[s].ask_price)
            if source_tickers
            else None
        )

        return MarketPairResponse(
            symbol=pair.base_key,
            base=pair.base,
            quote=pair.quote,
            sources=list(source_tickers.keys()),
            rates=rates,
            top_bid=top_bid,
            top_ask=top_ask,
        )

    async def get_rates(self, symbols: list[str]) -> list[MarketPairResponse]:
        pair_data = await self._fetch_all(symbols)
        return [
            self._build_response(pair, tickers) for pair, tickers in pair_data.items()
        ]

    async def get_rates_for_polled_pairs(
        self, polled_pairs: list[TradingPair]
    ) -> dict[TradingPair, dict[str, Ticker]]:
        tasks = [
            asyncio.create_task(p.get_ticker(polled_pairs)) for p in self._providers
        ]
        results: list[dict[TradingPair, Ticker]] = await asyncio.gather(*tasks)

        pair_data: dict[TradingPair, dict[str, Ticker]] = {}
        for provider, result in zip(self._providers, results):
            for pair, ticker in result.items():
                pair_data.setdefault(pair, {})[provider.name] = ticker
        return pair_data
