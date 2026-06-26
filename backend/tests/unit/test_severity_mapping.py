from __future__ import annotations

import pytest

from modelpulse.app.core.enums import AlertSeverity, Severity
from modelpulse.app.domains.alerts.rules.severity import severity_rank, to_alert_severity


@pytest.mark.unit
@pytest.mark.parametrize(
    ("severity", "expected"),
    [
        (Severity.NONE, AlertSeverity.INFO),
        (Severity.LOW, AlertSeverity.INFO),
        (Severity.MEDIUM, AlertSeverity.WARNING),
        (Severity.HIGH, AlertSeverity.CRITICAL),
        (Severity.CRITICAL, AlertSeverity.CRITICAL),
    ],
)
def test_to_alert_severity(severity: Severity, expected: AlertSeverity) -> None:
    assert to_alert_severity(severity) == expected


@pytest.mark.unit
def test_severity_rank_is_strictly_increasing() -> None:
    ordered = [Severity.NONE, Severity.LOW, Severity.MEDIUM, Severity.HIGH, Severity.CRITICAL]
    ranks = [severity_rank(severity) for severity in ordered]
    assert ranks == sorted(ranks)
    assert len(set(ranks)) == len(ranks)
