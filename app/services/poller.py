"""Market service — orchestrates providers to fetch rates."""

import logging
from sqlmodel import select

from app.core.config import settings
from app.core.database import SessionDep
from app.models.db import (
    PolledPair,
    PolledPairCreate,
    TickerSnapshot,
    TickerSnapshotCreate,
)
from sqlalchemy.dialects.postgresql import insert

from app.models.domain import Ticker, TradingPair
from app.services.market import MarketService

logger = logging.getLogger(settings.title + "[" + __name__ + "]")


class PollerService:
    """Poller service — orchestrates providers to fetch rates."""

    def __init__(self, session: SessionDep, market_service: MarketService) -> None:
        self._session = session
        self._market_service = market_service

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
        try:
            await self._poll_tick()
        except Exception as e:
            logger.exception("Failed to poll tick: %s", e)
            return

    async def _poll_tick(self) -> None:
        polled_pairs = await self._get_polled_pairs()
        pair_data = await self._market_service.get_rates_for_polled_pairs(polled_pairs)
        snapshots = await self._format_snapshots(pair_data)
        await self._record_snapshots(snapshots)

    async def _format_snapshots(
        self, pair_data: dict[TradingPair, dict[str, Ticker]]
    ) -> list[TickerSnapshotCreate]:
        """Format snapshots."""
        return [
            TickerSnapshotCreate(
                symbol=pair.base_key,
                source=provider,
                bid=ticker.bid_price,
                ask=ticker.ask_price,
                mid=self._market_service.calculate_mid(ticker),
            )
            for pair, tickers in pair_data.items()
            for provider, ticker in tickers.items()
        ]

    async def _record_snapshots(self, snapshots: list[TickerSnapshotCreate]) -> None:
        """Record snapshots."""
        if len(snapshots) == 0:
            logger.info("No snapshots to record")
            return

        stmt = insert(TickerSnapshot).values([s.model_dump() for s in snapshots])
        await self._session.execute(stmt)
        await self._session.commit()

    async def _get_polled_pairs(self) -> list[TradingPair]:
        """Get all polled pairs."""
        polled_pairs = await self._session.execute(select(PolledPair))
        return [
            TradingPair(base=pair.base, quote=pair.quote)
            for pair in polled_pairs.scalars().all()
        ]
