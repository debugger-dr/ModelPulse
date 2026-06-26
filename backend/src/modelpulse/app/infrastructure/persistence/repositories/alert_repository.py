"""SQLAlchemy implementation of the alert repository port."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select

from modelpulse.app.core.enums import AlertStatus
from modelpulse.app.core.exceptions import NotFoundError
from modelpulse.app.core.pagination import Page, PageParams
from modelpulse.app.domains.alerts.contracts.alert import Alert
from modelpulse.app.infrastructure.persistence.mappers.alert_mapper import to_domain, to_orm
from modelpulse.app.infrastructure.persistence.orm.alert import AlertORM
from modelpulse.app.infrastructure.persistence.repositories.base import SqlAlchemyRepository


class SqlAlchemyAlertRepository(SqlAlchemyRepository[AlertORM]):
    """Persist and query raised alerts in PostgreSQL."""

    model = AlertORM

    async def get(self, entity_id: UUID) -> Alert | None:
        """Return the alert with the given identifier, or ``None``."""
        row = await self._get_by_id(entity_id)
        return to_domain(row) if row is not None else None

    async def list(self, *, page: PageParams) -> Page[Alert]:
        """Return a page of alerts ordered by trigger time, newest first."""
        rows = await self._list(page=page, order_by=AlertORM.triggered_at.desc())
        total = await self._count()
        return Page(
            items=tuple(to_domain(row) for row in rows),
            total=total,
            limit=page.limit,
            offset=page.offset,
        )

    async def add(self, entity: Alert) -> Alert:
        """Insert a new alert row and return its persisted representation."""
        row = await self._add(to_orm(entity))
        return to_domain(row)

    async def update(self, entity: Alert) -> Alert:
        """Persist mutable fields of an existing alert."""
        row = await self._require(entity.id)
        row.status = entity.status
        row.message = entity.message
        row.resolved_at = entity.resolved_at
        await self._session.flush()
        return to_domain(row)

    async def delete(self, entity_id: UUID) -> None:
        """Delete an alert row by identifier."""
        row = await self._get_by_id(entity_id)
        if row is not None:
            await self._delete(row)

    async def list_by_status(self, model_id: UUID, status: AlertStatus) -> Sequence[Alert]:
        """Return a model's alerts filtered by status, newest first."""
        statement = (
            select(AlertORM)
            .where(AlertORM.model_id == model_id, AlertORM.status == status)
            .order_by(AlertORM.triggered_at.desc())
        )
        rows = await self._session.scalars(statement)
        return [to_domain(row) for row in rows.all()]

    async def set_status(self, alert_id: UUID, status: AlertStatus) -> Alert:
        """Transition an alert to a new lifecycle status, stamping resolution time."""
        row = await self._require(alert_id)
        row.status = status
        if status is AlertStatus.RESOLVED:
            row.resolved_at = datetime.now(UTC)
        await self._session.flush()
        return to_domain(row)

    async def _require(self, alert_id: UUID) -> AlertORM:
        """Return the alert row or raise if it does not exist."""
        row = await self._get_by_id(alert_id)
        if row is None:
            raise NotFoundError("alert not found", details={"alert_id": str(alert_id)})
        return row
