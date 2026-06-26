from __future__ import annotations

import pytest

from modelpulse.app.core.enums import MonitorStatus, MonitorType, Severity
from modelpulse.app.core.interfaces.analyzer import ColumnSpec
from modelpulse.app.domains.monitoring.contracts.monitor_result import MonitoringResult
from modelpulse.app.domains.monitoring.contracts.monitoring_context import MonitoringContext
from modelpulse.app.domains.monitoring.orchestrators.monitoring_orchestrator import (
    MonitoringOrchestrator,
)


class _OkMonitor:
    @property
    def name(self) -> str:
        return "ok"

    @property
    def monitor_type(self) -> MonitorType:
        return MonitorType.DATA_DRIFT

    def run(self, context: MonitoringContext) -> MonitoringResult:
        return MonitoringResult(
            monitor_name="ok",
            monitor_type=MonitorType.DATA_DRIFT,
            execution_time_ms=1.0,
            status=MonitorStatus.SUCCESS,
            metrics={},
            drift_detected=False,
            severity=Severity.NONE,
        )


class _BoomMonitor:
    @property
    def name(self) -> str:
        return "boom"

    @property
    def monitor_type(self) -> MonitorType:
        return MonitorType.PREDICTION_DRIFT

    def run(self, context: MonitoringContext) -> MonitoringResult:
        raise RuntimeError("kaboom")


def _context() -> MonitoringContext:
    columns = ColumnSpec(target=None, prediction=None, numerical=(), categorical=(), datetime=None)
    return MonitoringContext(reference_key="ref", current_key="cur", columns=columns)


@pytest.mark.unit
def test_orchestrator_isolates_a_failing_monitor() -> None:
    orchestrator = MonitoringOrchestrator(monitors=[_OkMonitor(), _BoomMonitor()])
    results = orchestrator.run(_context())
    statuses = {result.monitor_name: result.status for result in results}
    assert statuses == {"ok": MonitorStatus.SUCCESS, "boom": MonitorStatus.FAILED}


@pytest.mark.unit
def test_orchestrator_filters_by_monitor_type() -> None:
    orchestrator = MonitoringOrchestrator(monitors=[_OkMonitor(), _BoomMonitor()])
    results = orchestrator.run(_context(), only={MonitorType.DATA_DRIFT})
    assert len(results) == 1
    assert results[0].monitor_name == "ok"
