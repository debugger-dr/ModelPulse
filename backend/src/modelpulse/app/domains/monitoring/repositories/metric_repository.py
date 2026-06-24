"""Persistence port for the metric time series."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import Protocol
from uuid import UUID

from modelpulse.app.core.enums import MetricName
from modelpulse.app.domains.monitoring.contracts.metric import MetricPoint


class MetricRepository(Protocol):
    """Persistence operations for time-series metrics."""

    async def record(self, points: Sequence[MetricPoint]) -> None:
        """Persist a batch of metric points."""
        ...

    async def query(
        self,
        model_id: UUID,
        metric_name: MetricName,
        window_start: datetime,
        window_end: datetime,
    ) -> Sequence[MetricPoint]:
        """Return points for a metric within a time window, oldest first."""
        ...
