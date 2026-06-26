"""ORM model for raised alerts."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Index, String, Text
from sqlalchemy import Enum as SaEnum
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import Mapped, mapped_column

from modelpulse.app.core.enums import AlertSeverity, AlertStatus, AlertType
from modelpulse.app.infrastructure.db.base import Base
from modelpulse.app.infrastructure.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class AlertORM(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Persisted representation of a raised alert."""

    __tablename__ = "alerts"
    __table_args__ = (Index("ix_alerts_model_status", "model_id", "status"),)

    model_id: Mapped[uuid.UUID] = mapped_column(
        postgresql.UUID(as_uuid=True),
        ForeignKey("models.id", ondelete="CASCADE"),
        nullable=False,
    )
    run_id: Mapped[uuid.UUID | None] = mapped_column(postgresql.UUID(as_uuid=True), nullable=True)
    alert_type: Mapped[AlertType] = mapped_column(
        SaEnum(AlertType, native_enum=False, length=64),
        nullable=False,
    )
    rule_name: Mapped[str] = mapped_column(String(128), nullable=False)
    monitor_name: Mapped[str] = mapped_column(String(128), nullable=False)
    metric_name: Mapped[str] = mapped_column(String(128), nullable=False)
    metric_value: Mapped[float] = mapped_column(Float, nullable=False)
    threshold: Mapped[float] = mapped_column(Float, nullable=False)
    severity: Mapped[AlertSeverity] = mapped_column(
        SaEnum(AlertSeverity, native_enum=False, length=32),
        nullable=False,
    )
    status: Mapped[AlertStatus] = mapped_column(
        SaEnum(AlertStatus, native_enum=False, length=32),
        nullable=False,
        default=AlertStatus.ACTIVE,
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)
    triggered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
