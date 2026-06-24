"""Data-drift detector strategy port."""

from __future__ import annotations

from typing import Protocol

from modelpulse.app.core.interfaces.analyzer import AnalysisReport
from modelpulse.app.domains.monitoring.contracts.drift_result import DriftResult


class DataDriftDetector(Protocol):
    """Interpret an analysis report as feature/data distribution drift."""

    def detect(self, report: AnalysisReport) -> DriftResult:
        """Return the data-drift verdict for a report."""
        ...
