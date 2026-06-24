"""Ingest-inferences use case."""

from __future__ import annotations

from collections.abc import Sequence

from modelpulse.app.domains.ingestion.contracts.inference import (
    GroundTruthRecord,
    InferenceRecord,
)
from modelpulse.app.domains.ingestion.services.ingestion_service import IngestionService


class IngestInferencesUseCase:
    """Accept inference and ground-truth batches from model producers."""

    def __init__(self, *, ingestion_service: IngestionService) -> None:
        """Wire the use case with the ingestion service."""
        self._ingestion_service = ingestion_service

    async def ingest_inferences(self, records: Sequence[InferenceRecord]) -> int:
        """Persist a batch of inference records, returning the accepted count."""
        raise NotImplementedError

    async def ingest_ground_truth(self, records: Sequence[GroundTruthRecord]) -> int:
        """Persist a batch of ground-truth records, returning the matched count."""
        raise NotImplementedError
