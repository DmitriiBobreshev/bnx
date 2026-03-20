from datetime import datetime
from decimal import Decimal
from typing import Annotated

from sqlalchemy import DateTime, Index, Numeric, String, desc, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class TickerSnapshot(DeclarativeBase):
    """Historical ticker data collected by the background poller."""

    __tablename__ = "ticker_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(20))
    source: Mapped[str] = mapped_column(String(20))
    bid: Mapped[Decimal] = mapped_column(Numeric(24, 8))
    ask: Mapped[Decimal] = mapped_column(Numeric(24, 8))
    mid: Mapped[Decimal] = mapped_column(Numeric(24, 8))
    recorded_at: Mapped[
        Annotated[
            datetime,
            mapped_column(DateTime(timezone=True), server_default=func.now()),
        ]
    ]

    __table_args__ = (
        Index(
            "ix_snapshots_symbol_source_recorded",
            "symbol",
            "source",
            desc("recorded_at"),
        ),
        Index("ix_snapshots_recorded_at", "recorded_at"),
    )
