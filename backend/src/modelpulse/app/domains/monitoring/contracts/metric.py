"""Metric time-series contract."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from modelpulse.app.core.enums import MetricName


@dataclass(frozen=True, slots=True)
class MetricPoint:
    """A single recorded value of a metric for a model at a point in time."""

    model_id: UUID
    run_id: UUID | None
    metric_name: MetricName
    value: float
    recorded_at: datetime


@dataclass(frozen=True, slots=True)
class MetricSeries:
    """An ordered series of points for a single metric."""

    metric_name: MetricName
    points: tuple[MetricPoint, ...]
