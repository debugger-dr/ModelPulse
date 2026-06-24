"""ORM model for collected inference observations.

This is the single store of production predictions: external producers (via the ingestion
API) and the serving subsystem (via ``POST /predict``) both write rows here, and the
monitoring pipeline reads from here. High-volume table; partitioning by time is introduced
with the full schema in a later phase.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Float, ForeignKey, Index, String, UniqueConstraint, func
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import Mapped, mapped_column

from modelpulse.app.infrastructure.db.base import Base
from modelpulse.app.infrastructure.db.mixins import UUIDPrimaryKeyMixin


class InferenceLogORM(UUIDPrimaryKeyMixin, Base):
    """Persisted representation of a single collected inference."""

    __tablename__ = "inference_logs"
    __table_args__ = (
        UniqueConstraint("model_id", "request_id"),
        Index("ix_inference_logs_model_predicted_at", "model_id", "predicted_at"),
    )

    model_id: Mapped[uuid.UUID] = mapped_column(
        postgresql.UUID(as_uuid=True),
        ForeignKey("models.id", ondelete="CASCADE"),
        nullable=False,
    )
    request_id: Mapped[str] = mapped_column(String(255), nullable=False)
    features: Mapped[dict[str, Any]] = mapped_column(postgresql.JSONB, nullable=False)
    prediction: Mapped[Any] = mapped_column(postgresql.JSONB, nullable=False)
    probabilities: Mapped[dict[str, float] | None] = mapped_column(postgresql.JSONB, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    request_metadata: Mapped[dict[str, Any]] = mapped_column(
        postgresql.JSONB,
        nullable=False,
        default=dict,
    )
    predicted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ground_truth: Mapped[Any | None] = mapped_column(postgresql.JSONB, nullable=True)
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
