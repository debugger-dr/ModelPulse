"""ORM model for the model registry.

This module establishes the persistence pattern for the platform: ORM classes are kept in
the infrastructure layer and never leak into the domain. Mappers translate between these
rows and domain contracts. Remaining tables follow this same pattern in Phase 1.
"""

from __future__ import annotations

from sqlalchemy import Enum as SaEnum
from sqlalchemy import String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from modelpulse.app.core.enums import ModelStatus, TaskType
from modelpulse.app.infrastructure.db.base import Base
from modelpulse.app.infrastructure.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class ModelORM(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Persisted representation of a registered model."""

    __tablename__ = "models"
    __table_args__ = (UniqueConstraint("name", "version"),)

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    version: Mapped[str] = mapped_column(String(64), nullable=False)
    task_type: Mapped[TaskType] = mapped_column(
        SaEnum(TaskType, native_enum=False, length=32),
        nullable=False,
    )
    status: Mapped[ModelStatus] = mapped_column(
        SaEnum(ModelStatus, native_enum=False, length=32),
        nullable=False,
        default=ModelStatus.ACTIVE,
    )
    description: Mapped[str | None] = mapped_column(String(1024), nullable=True)
