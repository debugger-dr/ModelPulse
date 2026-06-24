"""Domain contracts for the datasets domain."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from modelpulse.app.core.enums import DatasetType


@dataclass(frozen=True, slots=True)
class Dataset:
    """Metadata for a dataset stored in the artifact store."""

    id: UUID
    model_id: UUID
    dataset_type: DatasetType
    storage_key: str
    storage_uri: str
    row_count: int
    column_names: tuple[str, ...]
    created_at: datetime
