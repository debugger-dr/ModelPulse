"""Monitoring orchestrator.

Coordinates a set of monitors injected at construction time. It is open for extension
(register new monitors by injecting them) and closed for modification (this class never
changes when monitors are added or removed). Each monitor runs independently: a failure in
one is captured as a failed result and never aborts the others.
"""

from __future__ import annotations

from collections.abc import Collection, Sequence

from modelpulse.app.core.enums import MonitorStatus, MonitorType, Severity
from modelpulse.app.domains.monitoring.contracts.monitor_result import MonitoringResult
from modelpulse.app.domains.monitoring.contracts.monitoring_context import MonitoringContext
from modelpulse.app.domains.monitoring.monitors.base import Monitor


class MonitoringOrchestrator:
    """Run a collection of monitors and aggregate their standardized results."""

    def __init__(self, *, monitors: Sequence[Monitor]) -> None:
        """Wire the orchestrator with the monitors it coordinates."""
        self._monitors: tuple[Monitor, ...] = tuple(monitors)

    @property
    def monitors(self) -> tuple[Monitor, ...]:
        """The registered monitors, in execution order."""
        return self._monitors

    def run(
        self,
        context: MonitoringContext,
        *,
        only: Collection[MonitorType] | None = None,
    ) -> tuple[MonitoringResult, ...]:
        """Execute the selected monitors and return one result per monitor.

        Args:
            context: Shared inputs (datasets, column mapping, thresholds).
            only: When provided, restrict execution to these monitor types.

        Returns:
            One :class:`MonitoringResult` per executed monitor, in registration order.
        """
        selected = [
            monitor for monitor in self._monitors if only is None or monitor.monitor_type in only
        ]
        return tuple(self._run_one(monitor, context) for monitor in selected)

    def _run_one(self, monitor: Monitor, context: MonitoringContext) -> MonitoringResult:
        """Execute a single monitor, converting any unexpected error into a failed result."""
        try:
            return monitor.run(context)
        except Exception as exc:
            return MonitoringResult(
                monitor_name=monitor.name,
                monitor_type=monitor.monitor_type,
                execution_time_ms=0.0,
                status=MonitorStatus.FAILED,
                metrics={},
                drift_detected=False,
                severity=Severity.NONE,
                error=str(exc),
            )
