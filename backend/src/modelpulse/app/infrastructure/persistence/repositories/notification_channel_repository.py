"""SQLAlchemy implementation of the notification-channel repository port."""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select

from modelpulse.app.core.exceptions import NotFoundError
from modelpulse.app.core.pagination import Page, PageParams
from modelpulse.app.domains.alerts.contracts.alert import NotificationChannel
from modelpulse.app.infrastructure.persistence.mappers.notification_channel_mapper import (
    to_domain,
    to_orm,
)
from modelpulse.app.infrastructure.persistence.orm.notification_channel import (
    NotificationChannelORM,
)
from modelpulse.app.infrastructure.persistence.repositories.base import SqlAlchemyRepository


class SqlAlchemyNotificationChannelRepository(SqlAlchemyRepository[NotificationChannelORM]):
    """Persist and query notification channels in PostgreSQL."""

    model = NotificationChannelORM

    async def get(self, entity_id: UUID) -> NotificationChannel | None:
        """Return the channel with the given identifier, or ``None``."""
        row = await self._get_by_id(entity_id)
        return to_domain(row) if row is not None else None

    async def list(self, *, page: PageParams) -> Page[NotificationChannel]:
        """Return a page of notification channels."""
        rows = await self._list(page=page, order_by=NotificationChannelORM.created_at.desc())
        total = await self._count()
        return Page(
            items=tuple(to_domain(row) for row in rows),
            total=total,
            limit=page.limit,
            offset=page.offset,
        )

    async def add(self, entity: NotificationChannel) -> NotificationChannel:
        """Insert a new channel row and return its persisted representation."""
        row = await self._add(to_orm(entity))
        return to_domain(row)

    async def update(self, entity: NotificationChannel) -> NotificationChannel:
        """Persist mutable fields of an existing channel."""
        row = await self._get_by_id(entity.id)
        if row is None:
            raise NotFoundError("channel not found", details={"channel_id": str(entity.id)})
        row.config = dict(entity.config)
        row.enabled = entity.enabled
        await self._session.flush()
        return to_domain(row)

    async def delete(self, entity_id: UUID) -> None:
        """Delete a channel row by identifier."""
        row = await self._get_by_id(entity_id)
        if row is not None:
            await self._delete(row)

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
