import re
from dataclasses import dataclass

_SEPARATORS = re.compile(r"[-_/]")


@dataclass(frozen=True, slots=True)
class TradingPair:
    """Pair of base and quote currencies."""

    base: str
    quote: str

    @property
    def base_key(self) -> str:
        """Normalized key: 'BTCUSDT' (base first)."""
        return f"{self.base}{self.quote}".upper()

    @property
    def quote_key(self) -> str:
        """Normalized key: 'USDTBTC' (quote first)."""
        return f"{self.quote}{self.base}".upper()

    @staticmethod
    def normalize(symbol: str) -> str:
        """Normalize any user input to a lookup key.

        'btc/usdt', 'BTC-USDT', 'btcusdt' -> 'BTCUSDT'
        """
        return _SEPARATORS.sub("", symbol).upper()
