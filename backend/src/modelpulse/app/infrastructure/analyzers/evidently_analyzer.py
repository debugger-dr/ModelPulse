"""Evidently-backed implementation of the drift analyzer port.

Evidently is imported and exercised here in Phase 3. Confining it to this module keeps
the analysis framework swappable without touching any other layer.
"""

from __future__ import annotations

from modelpulse.app.core.interfaces.analyzer import AnalysisReport, AnalysisRequest
from modelpulse.app.core.interfaces.artifact_store import ArtifactReader


class EvidentlyDriftAnalyzer:
    """Compute drift using Evidently reports over reference and current datasets."""

    def __init__(self, *, artifact_store: ArtifactReader) -> None:
        """Wire the analyzer with the artifact store used to load datasets."""
        self._artifact_store = artifact_store

    def analyze(self, request: AnalysisRequest) -> AnalysisReport:
        """Load the datasets, run the configured reports and map them to an AnalysisReport."""
        raise NotImplementedError
