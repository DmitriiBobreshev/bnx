"""Binance API response types."""

from typing import TypedDict


class BinanceSymbol(TypedDict):
    symbol: str
    baseAsset: str
    quoteAsset: str
    status: str


class BinanceExchangeResponse(TypedDict):
    symbols: list[BinanceSymbol]


class BinanceTickerInfo(TypedDict):
    symbol: str
    bidPrice: str
    bidQty: str
    askPrice: str
    askQty: str
