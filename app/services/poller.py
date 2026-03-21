"""Market service — orchestrates providers to fetch rates."""

import logging
from typing import FrozenSet

from app.core.config import settings
from app.core.database import SessionDep
from app.models.db import PolledPair, PolledPairCreate
from sqlalchemy.dialects.postgresql import insert

from app.providers.base import BaseProvider

logger = logging.getLogger(settings.title + "[" + __name__ + "]")


class PollerService:
    """Poller service — orchestrates providers to fetch rates."""

    def __init__(self, session: SessionDep, providers: list[BaseProvider]) -> None:
        self._session = session
        self._providers = providers
        self._polled_pairs: FrozenSet[PolledPair] = frozenset()

    async def add_polling_pair(self, pairs: list[PolledPairCreate]) -> None:
        """Add polling pairs, skipping duplicates."""
        stmt = (
            insert(PolledPair)
            .values([p.model_dump() for p in pairs])
            .on_conflict_do_nothing(index_elements=["symbol"])
        )
        await self._session.execute(stmt)
        await self._session.commit()

    async def poll_tick(self) -> None:
        """Poll the pairs."""
        pass
