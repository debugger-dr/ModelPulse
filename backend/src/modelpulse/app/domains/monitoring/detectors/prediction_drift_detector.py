"""Prediction-drift detector strategy port."""

from __future__ import annotations

from typing import Protocol

from modelpulse.app.core.interfaces.analyzer import AnalysisReport
from modelpulse.app.domains.monitoring.contracts.drift_result import DriftResult


class PredictionDriftDetector(Protocol):
    """Interpret an analysis report as drift in the model's prediction distribution."""

    def detect(self, report: AnalysisReport) -> DriftResult:
        """Return the prediction-drift verdict for a report."""
        ...
