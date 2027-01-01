"""Declarative base and reusable SQLAlchemy column helpers."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, JSON, Text, Uuid
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


# Native PostgreSQL TEXT[] with JSON fallback for SQLite unit tests
StringListType = ARRAY(Text).with_variant(JSON, "sqlite")


class Base(DeclarativeBase):
    """Shared SQLAlchemy 2.0 Declarative Base."""


class UUIDPrimaryKeyMixin:
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )
