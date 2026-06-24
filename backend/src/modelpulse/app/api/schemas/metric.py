"""Metric API schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from modelpulse.app.core.enums import MetricName


class MetricPointRead(BaseModel):
    """A single metric value at a point in time."""

    recorded_at: datetime
    value: float


class MetricSeriesRead(BaseModel):
    """An ordered series of points for a single metric."""

    metric_name: MetricName
    points: list[MetricPointRead]
