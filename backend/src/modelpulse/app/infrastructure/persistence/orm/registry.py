"""Aggregates ORM metadata for Alembic autogenerate.

Importing this module registers every mapped class against :data:`Base.metadata`. Add new
ORM modules here as they are introduced.
"""

from __future__ import annotations

from modelpulse.app.infrastructure.db.base import Base
from modelpulse.app.infrastructure.persistence.orm.alert import AlertORM
from modelpulse.app.infrastructure.persistence.orm.inference_log import InferenceLogORM
from modelpulse.app.infrastructure.persistence.orm.model import ModelORM
from modelpulse.app.infrastructure.persistence.orm.notification_channel import (
    NotificationChannelORM,
)

__all__ = ["AlertORM", "Base", "InferenceLogORM", "ModelORM", "NotificationChannelORM"]
