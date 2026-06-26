"""ORM model for notification channels."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Boolean, String
from sqlalchemy import Enum as SaEnum
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import Mapped, mapped_column

from modelpulse.app.core.enums import NotificationChannelType
from modelpulse.app.infrastructure.db.base import Base
from modelpulse.app.infrastructure.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class NotificationChannelORM(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Persisted representation of a notification channel."""

    __tablename__ = "notification_channels"

    name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    channel_type: Mapped[NotificationChannelType] = mapped_column(
        SaEnum(NotificationChannelType, native_enum=False, length=32),
        nullable=False,
    )
    config: Mapped[dict[str, Any]] = mapped_column(postgresql.JSONB, nullable=False, default=dict)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
