"""Concept-drift detector strategy port.

Concept drift requires ground-truth labels in the current window; the detector compares
the relationship between features and target rather than marginal distributions alone.
"""

from __future__ import annotations

from typing import Protocol

from modelpulse.app.core.interfaces.analyzer import AnalysisReport
from modelpulse.app.domains.monitoring.contracts.drift_result import DriftResult


class ConceptDriftDetector(Protocol):
    """Interpret an analysis report as drift in the feature-to-target relationship."""

    def detect(self, report: AnalysisReport) -> DriftResult:
        """Return the concept-drift verdict for a report."""
        ...
