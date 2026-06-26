from __future__ import annotations

from collections.abc import Mapping

import pytest

from modelpulse.app.core.enums import AlertType, MonitorStatus, MonitorType, Severity
from modelpulse.app.domains.alerts.rules.engine import RuleEngine
from modelpulse.app.domains.alerts.rules.factory import build_default_rules
from modelpulse.app.domains.monitoring.contracts.monitor_result import MonitoringResult


def _result(
    name: str,
    monitor_type: MonitorType,
    metrics: Mapping[str, float],
    *,
    drift_detected: bool,
    severity: Severity,
) -> MonitoringResult:
    return MonitoringResult(
        monitor_name=name,
        monitor_type=monitor_type,
        execution_time_ms=1.0,
        status=MonitorStatus.SUCCESS,
        metrics=metrics,
        drift_detected=drift_detected,
        severity=severity,
    )


@pytest.mark.unit
def test_rule_engine_raises_expected_triggers() -> None:
    results = [
        _result(
            "data_drift_monitor",
            MonitorType.DATA_DRIFT,
            {"drift_share": 0.67},
            drift_detected=True,
            severity=Severity.HIGH,
        ),
        _result(
            "concept_drift_monitor",
            MonitorType.CONCEPT_DRIFT,
            {"performance_degradation": 0.12},
            drift_detected=True,
            severity=Severity.MEDIUM,
        ),
        _result(
            "feature_distribution_monitor",
            MonitorType.FEATURE_DISTRIBUTION,
            {"shift_share": 0.5},
            drift_detected=True,
            severity=Severity.HIGH,
        ),
        _result(
            "prediction_drift_monitor",
            MonitorType.PREDICTION_DRIFT,
            {"prediction_psi": 0.04},
            drift_detected=False,
            severity=Severity.NONE,
        ),
    ]
    triggers = RuleEngine(rules=build_default_rules()).evaluate(results)
    raised = [trigger.alert_type for trigger in triggers]
    assert raised.count(AlertType.DRIFT_THRESHOLD_EXCEEDED) == 1
    assert raised.count(AlertType.ACCURACY_DEGRADATION) == 1
    assert raised.count(AlertType.FEATURE_DRIFT_SEVERITY) == 2
    assert len(triggers) == 4


@pytest.mark.unit
def test_rule_engine_is_quiet_without_drift() -> None:
    results = [
        _result(
            "data_drift_monitor",
            MonitorType.DATA_DRIFT,
            {"drift_share": 0.0},
            drift_detected=False,
            severity=Severity.NONE,
        ),
    ]
    assert RuleEngine(rules=build_default_rules()).evaluate(results) == ()
