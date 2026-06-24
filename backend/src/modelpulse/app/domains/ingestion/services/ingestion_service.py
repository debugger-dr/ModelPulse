"""Inference-ingestion service."""

from __future__ import annotations

from collections.abc import Sequence

from modelpulse.app.domains.ingestion.contracts.inference import (
    GroundTruthRecord,
    InferenceRecord,
)
from modelpulse.app.domains.ingestion.repositories.inference_repository import InferenceRepository


class IngestionService:
    """Validate and persist production inference logs and ground-truth labels."""

    def __init__(self, *, inference_repository: InferenceRepository) -> None:
        """Wire the service with its inference repository."""
        self._inference_repository = inference_repository

    async def ingest_inferences(self, records: Sequence[InferenceRecord]) -> int:
        """Validate and persist a batch of inferences, returning the accepted count."""
        raise NotImplementedError

    async def ingest_ground_truth(self, records: Sequence[GroundTruthRecord]) -> int:
        """Attach ground-truth labels to existing inferences, returning the matched count."""
        raise NotImplementedError
