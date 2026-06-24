"""Mapping and ordering helpers between monitoring severity and alert severity."""

from __future__ import annotations

from modelpulse.app.core.enums import AlertSeverity, Severity

_TO_ALERT_SEVERITY: dict[Severity, AlertSeverity] = {
    Severity.NONE: AlertSeverity.INFO,
    Severity.LOW: AlertSeverity.INFO,
    Severity.MEDIUM: AlertSeverity.WARNING,
    Severity.HIGH: AlertSeverity.CRITICAL,
    Severity.CRITICAL: AlertSeverity.CRITICAL,
}

_SEVERITY_RANK: dict[Severity, int] = {
    Severity.NONE: 0,
    Severity.LOW: 1,
    Severity.MEDIUM: 2,
    Severity.HIGH: 3,
    Severity.CRITICAL: 4,
}


def to_alert_severity(severity: Severity) -> AlertSeverity:
    """Map a monitoring severity to the corresponding alert severity."""
    return _TO_ALERT_SEVERITY.get(severity, AlertSeverity.WARNING)


def severity_rank(severity: Severity) -> int:
    """Return the ordinal rank of a monitoring severity for comparison."""
    return _SEVERITY_RANK.get(severity, 0)
