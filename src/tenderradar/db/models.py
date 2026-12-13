from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import ARRAY, DateTime, Numeric, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TenderRow(Base):
    __tablename__ = "tenders"
    __table_args__ = (UniqueConstraint("source", "source_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(10))
    source_id: Mapped[str] = mapped_column(String(50))
    title: Mapped[str]
    buyer: Mapped[str]
    notice_type: Mapped[str] = mapped_column(String(50))
    published_on: Mapped[date]
    url: Mapped[str]
    deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    places: Mapped[list[str]] = mapped_column(ARRAY(String))
    cpv_codes: Mapped[list[str]] = mapped_column(ARRAY(String))
    estimated_value: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    linked_ids: Mapped[list[str]] = mapped_column(ARRAY(String))
    raw: Mapped[dict[str, Any]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


# 3.`CheckpointRow(Base)` class: table `checkpoints`, `source` as the primary key, and `last_published_on` (a date).


class CheckpointRow(Base):
    __tablename__ = "checkpoints"
    source: Mapped[str] = mapped_column(primary_key=True)
    last_published_on: Mapped[date]
