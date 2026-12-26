from datetime import date, datetime
from decimal import Decimal
from typing import Any

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    ARRAY,
    DateTime,
    FetchedValue,
    ForeignKey,
    Index,
    Numeric,
    String,
    UniqueConstraint,
    false,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TenderRow(Base):
    __tablename__ = "tenders"
    __table_args__ = (
        UniqueConstraint("source", "source_id"),
        Index(
            "tenders_embedding_hnsw",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
        Index("tenders_search_vector_gin", "search_vector", postgresql_using="gin"),
    )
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
    duplicate_of: Mapped[int | None] = mapped_column(ForeignKey("tenders.id"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    search_text: Mapped[str | None]
    text_hash: Mapped[str | None] = mapped_column(String(32))
    embedding: Mapped[list[float] | None] = mapped_column(Vector(1024))
    search_vector: Mapped[Any] = mapped_column(
        TSVECTOR, server_default=FetchedValue(), nullable=True
    )


# 3.`CheckpointRow(Base)` class: table `checkpoints`, `source` as the primary key, and `last_published_on` (a date).


class CheckpointRow(Base):
    __tablename__ = "checkpoints"
    source: Mapped[str] = mapped_column(primary_key=True)
    last_published_on: Mapped[date]


class CompanyRow(Base):
    __tablename__ = "companies"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), unique=True)
    services: Mapped[str]
    regions: Mapped[list[str]] = mapped_column(ARRAY(String))
    value_min: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    value_max: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    cpv_codes: Mapped[list[str]] = mapped_column(ARRAY(String))
    certifications: Mapped[list[str]] = mapped_column(ARRAY(String))
    excluded_words: Mapped[list[str]] = mapped_column(ARRAY(String))
    embedding: Mapped[list[float] | None] = mapped_column(Vector(1024))
    works_remotely: Mapped[bool] = mapped_column(server_default=false())


class MatchRow(Base):
    __tablename__ = "matches"
    __table_args__ = (UniqueConstraint("company_id", "tender_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"))
    tender_id: Mapped[int] = mapped_column(ForeignKey("tenders.id"))
    score: Mapped[int]
    reasons: Mapped[list[str]] = mapped_column(ARRAY(String))
    red_flags: Mapped[list[str]] = mapped_column(ARRAY(String))
    text_hash: Mapped[str | None] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
