from datetime import datetime
from typing import Annotated

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class PolledPair(DeclarativeBase):
    """Pairs currently being polled by the background task."""

    __tablename__ = "polled_pairs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(20), unique=True)
    base: Mapped[str] = mapped_column(String(10))
    quote: Mapped[str] = mapped_column(String(10))
    added_at: Mapped[
        Annotated[
            datetime,
            mapped_column(DateTime(timezone=True), server_default=func.now()),
        ]
    ]
