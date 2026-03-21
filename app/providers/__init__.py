"""Auto-discover all provider plugins."""

import importlib
import pkgutil
import logging
from pathlib import Path

from typing import Annotated

import httpx
from fastapi import Depends

from app.providers.base import BaseProvider, _INSTANCES, init_providers
from app.core.config import settings

logger: logging.Logger = logging.getLogger(settings.title + "[" + __name__ + "]")


async def load_exchange_providers(client: httpx.AsyncClient) -> None:
    """Import all modules in this package so @register decorators fire."""
    package_dir = Path(__file__).resolve().parent
    for info in pkgutil.iter_modules([str(package_dir)]):
        if info.name != "base":
            logger.info("Discovering provider=%s", info.name)
            importlib.import_module(f"{__name__}.{info.name}")

    # Initialize all providers with a shared client
    init_providers(client)

    # Load all pairs for all providers
    for provider in get_all_providers():
        try:
            await provider.load_pairs()
        except Exception as e:
            logger.error(
                "Error loading pairs for provider=%s: %s",
                provider.__class__.__name__,
                e,
            )
            continue


def get_all_providers() -> list[BaseProvider]:
    """Return all registered providers."""
    return list(_INSTANCES.values())


ProvidersDep = Annotated[list[BaseProvider], Depends(get_all_providers)]


async def reload_all_pairs() -> None:
    """Reload all pairs for all providers."""
    for provider in get_all_providers():
        try:
            logger.info("Reloading pairs for provider=%s", provider.__class__.__name__)
            await provider.load_pairs()
        except Exception:
            logger.exception(
                "Error reloading pairs for provider=%s", provider.__class__.__name__
            )
