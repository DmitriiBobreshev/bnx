from datetime import datetime
from typing import ClassVar
import uuid
from sqlmodel import Field, SQLModel


class PolledPairBase(SQLModel):
    """Pairs currently being polled by the background task."""

    symbol: str = Field(..., max_length=20, unique=True)
    base: str = Field(..., max_length=10)
    quote: str = Field(..., max_length=10)


class PolledPair(PolledPairBase, table=True):
    """Polled pair model."""

    __tablename__: ClassVar[str] = "polled_pairs"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    added_at: datetime = Field(default_factory=datetime.now, index=True)


class PolledPairCreate(PolledPairBase):
    """Create polled pair model."""

    symbol: str
    base: str
    quote: str


class PolledPairPublic(PolledPairBase):
    """Public polled pair model."""

    id: uuid.UUID
