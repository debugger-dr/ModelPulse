"""Report generation service.

Renders analyzer output into shareable artifacts (Evidently HTML and full JSON), stores
them via the artifact store and returns their references for persistence on the run.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any
from uuid import UUID

from modelpulse.app.core.enums import ReportFormat
from modelpulse.app.core.interfaces.artifact_store import ArtifactStore, StoredArtifact


class ReportGenerationService:
    """Persist large report artifacts to the artifact store."""

    def __init__(self, *, artifact_store: ArtifactStore) -> None:
        """Wire the service with the artifact store port."""
        self._artifact_store = artifact_store

    def store_report(
        self,
        *,
        model_id: UUID,
        run_id: UUID,
        payload: Mapping[str, Any],
        fmt: ReportFormat,
    ) -> StoredArtifact:
        """Serialise and store a report artifact, returning its reference."""
        raise NotImplementedError
