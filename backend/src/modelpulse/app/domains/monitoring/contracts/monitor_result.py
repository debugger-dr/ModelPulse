"""Standardized result returned by every monitor.

This is the common output contract for the monitoring engine. Every monitor, regardless of
what it measures or which library it uses, returns this shape so the orchestrator,
persistence and API can treat results uniformly.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from modelpulse.app.core.enums import MonitorStatus, MonitorType, Severity


@dataclass(frozen=True, slots=True)
class MonitoringResult:
    """Standardized outcome of a single monitor execution."""

    monitor_name: str
    monitor_type: MonitorType
    execution_time_ms: float
    status: MonitorStatus
    metrics: Mapping[str, float]
    drift_detected: bool
    severity: Severity
    error: str | None = None
    feature_metrics: Mapping[str, Mapping[str, float]] = field(default_factory=dict)
