from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TradingPair:
    """Pair of base and quote currencies."""

    base: str
    quote: str
