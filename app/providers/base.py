"""Base provider class."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal

from pydantic import Field

from app.models.domain.ticker import Ticker
from app.models.domain.traiding_pair import TradingPair


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

_REGISTRY: dict[str, type["BaseProvider"]] = {}


def register(cls: type["BaseProvider"]) -> type["BaseProvider"]:
    """Class decorator — registers a provider automatically."""
    _REGISTRY[cls.name] = cls
    return cls


def get_all_exchange_classes() -> list[type["BaseProvider"]]:
    """Return all registered provider classes."""
    return list(_REGISTRY.values())


# ---------------------------------------------------------------------------
# Base provider
# ---------------------------------------------------------------------------


class BaseProvider(ABC):
    """Base class for all exchange providers."""

    @abstractmethod
    async def get_pairs(self) -> list[TradingPair]:
        """Get supported pairs list."""
        pass

    @abstractmethod
    async def get_ticker(self, symbol: list[str]) -> list[Ticker]:
        """Get ticker for a given symbols list."""
        pass
