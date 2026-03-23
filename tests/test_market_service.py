"""Tests for MarketService."""

from decimal import Decimal
from types import MappingProxyType
from unittest.mock import AsyncMock

import pytest

from app.models.domain import Ticker, TradingPair
from app.providers.base import BaseProvider
from app.services.market import MarketService

BTC_USDT = TradingPair(base="BTC", quote="USDT")


def _make_ticker(bid: str = "100", ask: str = "101") -> Ticker:
    return Ticker(
        bid_price=Decimal(bid),
        bid_qty=Decimal("1"),
        ask_price=Decimal(ask),
        ask_qty=Decimal("1"),
    )


def _make_provider(name: str, pairs: dict[str, TradingPair]) -> BaseProvider:
    provider = AsyncMock(spec=BaseProvider)
    provider.name = name
    provider.trading_pairs = MappingProxyType(pairs)
    return provider


def test_build_response_top_bid_ask():
    svc = MarketService(providers=[])
    tickers = {
        "Binance": _make_ticker("100", "103"),
        "Bybit": _make_ticker("101", "102"),
    }
    resp = svc._build_response(BTC_USDT, tickers)

    assert resp.top_bid == "Bybit"  # 101 > 100
    assert resp.top_ask == "Bybit"  # 102 < 103
    assert len(resp.rates) == 2


@pytest.mark.anyio
async def test_fetch_all_aggregates_providers():
    p1 = _make_provider("Binance", {"BTCUSDT": BTC_USDT})
    p2 = _make_provider("Bybit", {"BTCUSDT": BTC_USDT})

    p1.get_ticker = AsyncMock(return_value={BTC_USDT: _make_ticker("100", "101")})
    p2.get_ticker = AsyncMock(return_value={BTC_USDT: _make_ticker("99", "102")})

    svc = MarketService(providers=[p1, p2])
    result = await svc._fetch_all(["BTCUSDT"])

    assert BTC_USDT in result
    assert "Binance" in result[BTC_USDT]
    assert "Bybit" in result[BTC_USDT]
