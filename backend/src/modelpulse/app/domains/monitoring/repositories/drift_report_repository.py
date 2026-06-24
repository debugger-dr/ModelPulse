"""Persistence port for drift report summaries."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol
from uuid import UUID

from modelpulse.app.domains.monitoring.contracts.drift_result import DriftResult


class DriftReportRepository(Protocol):
    """Persistence operations for per-run drift report summaries."""

    async def save_results(self, run_id: UUID, results: Sequence[DriftResult]) -> None:
        """Persist the drift results produced by a monitoring run."""
        ...

    async def list_for_run(self, run_id: UUID) -> Sequence[DriftResult]:
        """Return the drift results recorded for a monitoring run."""
        ...
