from datetime import datetime
from decimal import Decimal
from typing import ClassVar
import uuid


from sqlmodel import Field, SQLModel


class TickerSnapshotBase(SQLModel):
    """Base model for ticker snapshots."""

    symbol: str = Field(..., max_length=20, index=True)
    source: str = Field(..., max_length=20, index=True)
    bid: Decimal = Field(..., ge=0)
    ask: Decimal = Field(..., ge=0)
    mid: Decimal = Field(..., ge=0)


class TickerSnapshot(TickerSnapshotBase, table=True):
    """Ticker snapshot model."""

    __tablename__: ClassVar[str] = "ticker_snapshots"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    recorded_at: datetime = Field(default_factory=datetime.now, index=True)


class TickerSnapshotPublic(TickerSnapshotBase):
    """Public ticker snapshot model."""

    id: uuid.UUID


class TickerSnapshotCreate(TickerSnapshotBase):
    """Create ticker snapshot model."""

    symbol: str
    source: str
    bid: Decimal
    ask: Decimal
    mid: Decimal
