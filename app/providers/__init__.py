"""Auto-discover all provider plugins."""

import importlib
import pkgutil
import logging
from pathlib import Path

from app.providers.base import BaseProvider, _REGISTRY
from app.core.config import settings

logger: logging.Logger = logging.getLogger(settings.title + "[" + __name__ + "]")


def discover_providers() -> None:
    """Import all modules in this package so @register decorators fire."""
    package_dir = Path(__file__).resolve().parent
    for info in pkgutil.iter_modules([str(package_dir)]):
        if info.name != "base":
            logger.info("Discovering provider=%s", info.name)
            importlib.import_module(f"{__name__}.{info.name}")


def get_provider(name: str) -> type[BaseProvider]:
    """Get a registered provider by name."""
    return _REGISTRY[name]


def get_all_providers() -> dict[str, type[BaseProvider]]:
    """Return all registered providers."""
    return dict(_REGISTRY)
