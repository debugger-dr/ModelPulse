"""Datasets API schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from modelpulse.app.core.enums import DatasetType


class DatasetRead(BaseModel):
    """Response body describing a registered dataset."""

    id: UUID
    model_id: UUID
    dataset_type: DatasetType
    storage_uri: str
    row_count: int
    column_names: list[str]
    created_at: datetime
