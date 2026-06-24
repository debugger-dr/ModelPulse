"""Persistence port for monitoring runs."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol
from uuid import UUID

from modelpulse.app.core.enums import RunStatus
from modelpulse.app.core.interfaces.repository import Repository
from modelpulse.app.domains.monitoring.contracts.monitoring_result import MonitoringRun


class MonitoringRunRepository(Repository[MonitoringRun], Protocol):
    """Persistence operations for monitoring runs."""

    async def list_for_model(self, model_id: UUID) -> Sequence[MonitoringRun]:
        """Return monitoring runs for a model, newest first."""
        ...

    async def set_status(
        self,
        run_id: UUID,
        status: RunStatus,
        *,
        error_message: str | None = None,
    ) -> None:
        """Transition a run to a new status, optionally recording a failure reason."""
        ...
