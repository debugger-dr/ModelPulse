"""The alert rule strategy interface.

Each rule is an interchangeable strategy that inspects the monitoring results of a run and
decides whether to raise one or more alerts. New rule types are added by implementing this
protocol and registering them with the engine; no existing code changes.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol, runtime_checkable

from modelpulse.app.domains.alerts.contracts.alert import AlertTrigger
from modelpulse.app.domains.monitoring.contracts.monitor_result import MonitoringResult


@runtime_checkable
class Rule(Protocol):
    """A strategy that turns monitoring results into alert triggers."""

    @property
    def name(self) -> str:
        """Stable, unique rule name."""
        ...

    def evaluate(self, results: Sequence[MonitoringResult]) -> Sequence[AlertTrigger]:
        """Return the alert triggers this rule raises for the given results."""
        ...
