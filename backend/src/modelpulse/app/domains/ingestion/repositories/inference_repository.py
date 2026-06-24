"""Persistence port for the inference-ingestion domain."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import Protocol
from uuid import UUID

from modelpulse.app.domains.ingestion.contracts.inference import (
    GroundTruthRecord,
    InferenceRecord,
)


class InferenceRepository(Protocol):
    """High-volume persistence operations for inference logs."""

    async def add(self, record: InferenceRecord) -> None:
        """Persist a single inference record (used by the serving path)."""
        ...

    async def add_batch(self, records: Sequence[InferenceRecord]) -> int:
        """Persist a batch of inference records and return the accepted count."""
        ...

    async def attach_ground_truth(self, records: Sequence[GroundTruthRecord]) -> int:
        """Join ground-truth labels to existing inferences and return the matched count."""
        ...

    async def count_in_window(
        self,
        model_id: UUID,
        window_start: datetime,
        window_end: datetime,
    ) -> int:
        """Return the number of inferences recorded within a time window."""
        ...
