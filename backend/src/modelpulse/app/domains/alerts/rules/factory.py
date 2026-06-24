"""Rule registry factory.

Builds the default set of rule strategies for the engine. Adding a rule to the engine is a
one-line change here; the engine itself never changes (open for extension, closed for
modification).
"""

from __future__ import annotations

from modelpulse.app.domains.alerts.rules.accuracy_degradation_rule import AccuracyDegradationRule
from modelpulse.app.domains.alerts.rules.base import Rule
from modelpulse.app.domains.alerts.rules.drift_threshold_rule import DriftThresholdRule
from modelpulse.app.domains.alerts.rules.feature_drift_severity_rule import (
    FeatureDriftSeverityRule,
)


def build_default_rules() -> list[Rule]:
    """Construct the default ordered set of alert rules."""
    return [
        DriftThresholdRule(),
        AccuracyDegradationRule(),
        FeatureDriftSeverityRule(),
    ]
