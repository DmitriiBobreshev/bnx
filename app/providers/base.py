"""Base provider class."""

import logging
from abc import ABC, abstractmethod

from app.models.domain.ticker import Ticker
from app.models.domain.traiding_pair import TradingPair
from app.core.config import settings

logger: logging.Logger = logging.getLogger(settings.title + "[" + __name__ + "]")

# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

_REGISTRY: dict[str, type["BaseProvider"]] = {}


def register(cls: type["BaseProvider"]) -> type["BaseProvider"]:
    """Class decorator — registers a provider automatically."""
    logger.debug("Registering provider=%s", cls.__class__.__name__)
    _REGISTRY[cls.__class__.__name__] = cls
    return cls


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
    async def get_ticker(self, pairs: list[TradingPair]) -> list[Ticker]:
        """Get ticker for a given symbols list."""
        pass
