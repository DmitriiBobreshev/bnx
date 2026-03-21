"""Bybit API response types."""

from typing import TypedDict


class BybitSymbol(TypedDict):
    symbol: str
    baseCoin: str
    quoteCoin: str


class BybitExchangeInfo(TypedDict):
    list: list[BybitSymbol]


class BybitExchangeResponse(TypedDict):
    result: BybitExchangeInfo


class BybitTickerSymbol(TypedDict):
    symbol: str
    bid1Price: str
    bid1Size: str
    ask1Price: str
    ask1Size: str


class BybitTickerInfo(TypedDict):
    list: list[BybitTickerSymbol]


class BybitTickerResponse(TypedDict):
    result: BybitTickerInfo
