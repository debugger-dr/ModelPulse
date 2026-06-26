"""SQLAlchemy implementation of the alert repository port."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import ColumnElement, select

from modelpulse.app.core.enums import AlertStatus
from modelpulse.app.core.exceptions import NotFoundError
from modelpulse.app.domains.alerts.contracts.alert import Alert
from modelpulse.app.infrastructure.persistence.mappers.alert_mapper import to_domain, to_orm
from modelpulse.app.infrastructure.persistence.orm.alert import AlertORM
from modelpulse.app.infrastructure.persistence.repositories.base import MappedRepository


class SqlAlchemyAlertRepository(MappedRepository[AlertORM, Alert]):
    """Persist and query raised alerts in PostgreSQL."""

    model = AlertORM

    def _to_domain(self, row: AlertORM) -> Alert:
        return to_domain(row)

    def _to_orm(self, entity: Alert) -> AlertORM:
        return to_orm(entity)

    @property
    def _default_order(self) -> ColumnElement[Any]:
        return AlertORM.triggered_at.desc()

    async def update(self, entity: Alert) -> Alert:
        """Persist mutable fields of an existing alert."""
        row = await self._require(entity.id)
        row.status = entity.status
        row.message = entity.message
        row.resolved_at = entity.resolved_at
        await self._session.flush()
        return to_domain(row)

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
