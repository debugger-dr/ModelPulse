"""Persistence port for raised alerts."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol
from uuid import UUID

from modelpulse.app.core.enums import AlertStatus
from modelpulse.app.core.interfaces.repository import Repository
from modelpulse.app.domains.alerts.contracts.alert import Alert


class AlertRepository(Repository[Alert], Protocol):
    """Persistence operations for raised alerts."""

    async def list_by_status(self, model_id: UUID, status: AlertStatus) -> Sequence[Alert]:
        """Return alerts for a model filtered by status, newest first."""
        ...

    async def set_status(self, alert_id: UUID, status: AlertStatus) -> Alert:
        """Transition an alert to a new lifecycle status."""
        ...
