"""Base provider class."""

import logging
from types import MappingProxyType
import httpx
from abc import ABC, abstractmethod

from app.models.domain import Ticker, TradingPair
from app.core.config import settings

logger: logging.Logger = logging.getLogger(settings.title + "[" + __name__ + "]")

# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

_CLASS_REGISTRY: list[type["BaseProvider"]] = []
_INSTANCES: dict[str, "BaseProvider"] = {}


def register(cls: type["BaseProvider"]) -> type["BaseProvider"]:
    """Class decorator — registers a provider class for later instantiation."""
    logger.debug("Registered provider class=%s", cls.__name__)
    _CLASS_REGISTRY.append(cls)
    return cls


_initialized: bool = False


def init_providers(client: httpx.AsyncClient) -> None:
    """Instantiate all registered providers with a shared client. Can only be called once."""
    global _initialized
    if _initialized:
        logger.warning("Providers already initialized, skipping initialization")
        return

    for cls in _CLASS_REGISTRY:
        instance = cls(client)
        _INSTANCES[cls.__name__] = instance
        logger.info("Initialized provider=%s", cls.__name__)
    _initialized = True


# ---------------------------------------------------------------------------
# Base provider
# ---------------------------------------------------------------------------


class BaseProvider(ABC):
    """Base class for all exchange providers."""

    _client: httpx.AsyncClient
    _trading_pairs: MappingProxyType[str, TradingPair] = MappingProxyType({})

    def __init__(self, client: httpx.AsyncClient) -> None:
        """Initialize the provider with a client."""
        self._client = client

    @property
    def name(self) -> str:
        """Get provider name."""
        raise NotImplementedError(f"{type(self).__name__} must implement name")

    @property
    @abstractmethod
    def trading_pairs(self) -> MappingProxyType[str, TradingPair]:
        """Get trading pairs dictionary."""
        raise NotImplementedError(f"{type(self).__name__} must implement trading_pairs")

    @abstractmethod
    async def load_pairs(self) -> None:
        """Load supported pairs dictionary."""
        raise NotImplementedError(f"{type(self).__name__} must implement get_pairs")

    @abstractmethod
    async def get_ticker(self, pairs: list[TradingPair]) -> dict[TradingPair, Ticker]:
        """Get ticker for a given symbols list."""
        raise NotImplementedError(f"{type(self).__name__} must implement get_ticker")
