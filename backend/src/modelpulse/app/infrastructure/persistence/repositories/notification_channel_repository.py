"""SQLAlchemy implementation of the notification-channel repository port."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any
from uuid import UUID

from sqlalchemy import ColumnElement, select

from modelpulse.app.core.exceptions import NotFoundError
from modelpulse.app.domains.alerts.contracts.alert import NotificationChannel
from modelpulse.app.infrastructure.persistence.mappers.notification_channel_mapper import (
    to_domain,
    to_orm,
)
from modelpulse.app.infrastructure.persistence.orm.notification_channel import (
    NotificationChannelORM,
)
from modelpulse.app.infrastructure.persistence.repositories.base import MappedRepository


class SqlAlchemyNotificationChannelRepository(
    MappedRepository[NotificationChannelORM, NotificationChannel]
):
    """Persist and query notification channels in PostgreSQL."""

    model = NotificationChannelORM

    def _to_domain(self, row: NotificationChannelORM) -> NotificationChannel:
        return to_domain(row)

    def _to_orm(self, entity: NotificationChannel) -> NotificationChannelORM:
        return to_orm(entity)

    @property
    def _default_order(self) -> ColumnElement[Any]:
        return NotificationChannelORM.created_at.desc()

    async def update(self, entity: NotificationChannel) -> NotificationChannel:
        """Persist mutable fields of an existing channel."""
        row = await self._get_by_id(entity.id)
        if row is None:
            raise NotFoundError("channel not found", details={"channel_id": str(entity.id)})
        row.config = dict(entity.config)
        row.enabled = entity.enabled
        await self._session.flush()
        return to_domain(row)

    async def get_many(self, channel_ids: Sequence[UUID]) -> Sequence[NotificationChannel]:
        """Return the enabled channels matching the given identifiers."""
        if not channel_ids:
            return []
        statement = select(NotificationChannelORM).where(
            NotificationChannelORM.id.in_(channel_ids),
            NotificationChannelORM.enabled.is_(True),
        )
        rows = await self._session.scalars(statement)
        return [to_domain(row) for row in rows.all()]

    async def list_enabled(self) -> Sequence[NotificationChannel]:
        """Return all enabled notification channels."""
        statement = select(NotificationChannelORM).where(NotificationChannelORM.enabled.is_(True))
        rows = await self._session.scalars(statement)
        return [to_domain(row) for row in rows.all()]
