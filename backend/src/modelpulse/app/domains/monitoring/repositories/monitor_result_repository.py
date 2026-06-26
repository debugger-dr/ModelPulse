"""Persistence port for the monitor results produced by a run."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol
from uuid import UUID

from modelpulse.app.domains.monitoring.contracts.monitor_result import MonitoringResult


class MonitorResultRepository(Protocol):
    """Persistence operations for per-run monitor results."""

    async def save_results(self, run_id: UUID, results: Sequence[MonitoringResult]) -> None:
        """Persist the monitor results produced by a monitoring run."""
        ...

    async def list_for_run(self, run_id: UUID) -> Sequence[MonitoringResult]:
        """Return the monitor results recorded for a monitoring run."""
        ...
