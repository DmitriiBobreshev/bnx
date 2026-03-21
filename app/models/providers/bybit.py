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
