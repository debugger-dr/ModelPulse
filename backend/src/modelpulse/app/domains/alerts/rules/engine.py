"""Rule engine.

Coordinates a set of rule strategies injected at construction time. It is open for
extension (inject new rules) and closed for modification (this class never changes when
rules are added). Each rule is evaluated independently and its triggers are aggregated.
"""

from __future__ import annotations

from collections.abc import Sequence

from modelpulse.app.core.logging import get_logger
from modelpulse.app.domains.alerts.contracts.alert import AlertTrigger
from modelpulse.app.domains.alerts.rules.base import Rule
from modelpulse.app.domains.monitoring.contracts.monitor_result import MonitoringResult

logger = get_logger(__name__)


class RuleEngine:
    """Evaluate every registered rule against monitoring results and collect triggers."""

    def __init__(self, *, rules: Sequence[Rule]) -> None:
        """Wire the engine with the rule strategies it coordinates."""
        self._rules: tuple[Rule, ...] = tuple(rules)

    @property
    def rules(self) -> tuple[Rule, ...]:
        """The registered rules, in evaluation order."""
        return self._rules

    def evaluate(self, results: Sequence[MonitoringResult]) -> tuple[AlertTrigger, ...]:
        """Return all alert triggers raised by the registered rules."""
        triggers: list[AlertTrigger] = []
        for rule in self._rules:
            try:
                triggers.extend(rule.evaluate(results))
            except Exception as exc:
                logger.warning(
                    "rule_evaluation_failed", extra={"rule": rule.name, "error": str(exc)}
                )
        return tuple(triggers)
