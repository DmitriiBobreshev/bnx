"""Init DB

Revision ID: 546261efff47
Revises: 
Create Date: 2026-03-20 15:03:01.303087

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import uuid


# revision identifiers, used by Alembic.
revision: str = '546261efff47'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    
    op.create_table(
        "ticker_snapshots",
        sa.Column("id", sa.UUID, primary_key=True, default=uuid.uuid4),
        sa.Column("symbol", sa.String(20), nullable=False),
        sa.Column("source", sa.String(20), nullable=False),
        sa.Column("bid", sa.Numeric(24, 8), nullable=False),
        sa.Column("ask", sa.Numeric(24, 8), nullable=False),
        sa.Column("mid", sa.Numeric(24, 8), nullable=False),
        sa.Column(
            "recorded_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )

    # Index for the primary select query:
    op.create_index(
        "ix_snapshots_symbol_source_recorded",
        "ticker_snapshots",
        ["symbol", "source", sa.text("recorded_at DESC")],
    )

    # Index for clean-up queries (for future use).
    op.create_index(
        "ix_snapshots_recorded_at",
        "ticker_snapshots",
        ["recorded_at"],
    )

    op.create_table(
        "polled_pairs",
        sa.Column("id", sa.UUID, primary_key=True, default=uuid.uuid4),
        sa.Column("symbol", sa.String(20), nullable=False, unique=True),
        sa.Column("base", sa.String(10), nullable=False),
        sa.Column("quote", sa.String(10), nullable=False),
        sa.Column(
            "added_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )

def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("polled_pairs")
    op.drop_index("ix_snapshots_recorded_at", table_name="ticker_snapshots")
    op.drop_index("ix_snapshots_symbol_source_recorded", table_name="ticker_snapshots")
    op.drop_table("ticker_snapshots")
