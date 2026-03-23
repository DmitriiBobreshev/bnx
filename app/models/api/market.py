"""Market models."""

from pydantic import BaseModel, Field


class ExchangeRate(BaseModel):
    """Exchange rate for signgle token pair."""

    source: str = Field(..., examples=["binance"])
    mid: str = Field(..., examples=["74000.50"])
    bid: str = Field(..., examples=["74000.00"])
    ask: str = Field(..., examples=["74001.00"])


class MarketPairQuery(BaseModel):
    """Request for market pair data."""

    symbol: list[str] = Field(
        ...,
        description="Trading pair. Allowed formats: 'basequote', 'base/quote', 'base-quote'",
        examples=["BTCUSDT", "ETHUSDT", "BTC/USDT", "BTC-USDT"],
    )


class MarketPairResponse(BaseModel):
    """Response for market pair."""

    symbol: str = Field(
        ...,
        description="Trading pair in concat format",
        examples=["BTCUSDT"],
    )
    base: str = Field(
        ...,
        description="Base currency",
        examples=["BTC"],
    )
    quote: str = Field(
        ...,
        description="Quote currency",
        examples=["USDT"],
    )
    sources: list[str] = Field(
        ...,
        description="Exchanges that support this pair",
        examples=[["binance", "bybit"]],
    )
    rates: list[ExchangeRate] = Field(
        ...,
        description="Per-exchange rates (only successful fetches)",
    )
    top_bid: str | None = Field(None, description="Exchange with the highest bid")
    top_ask: str | None = Field(None, description="Exchange with the lowest ask")
