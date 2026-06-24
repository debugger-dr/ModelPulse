"""Domain contracts for the model-registry domain."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import UUID

from modelpulse.app.core.enums import ModelStatus, TaskType


@dataclass(frozen=True, slots=True)
class Model:
    """A registered model under monitoring (training happens elsewhere).

    ``artifact_uri`` references the serialized model in the artifact store and
    ``deployed_at`` records when the model became servable; both are populated when a
    deployment is recorded against the model.
    """

    id: UUID
    name: str
    version: str
    task_type: TaskType
    status: ModelStatus
    description: str | None
    metadata: Mapping[str, Any]
    artifact_uri: str | None
    deployed_at: datetime | None
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True, slots=True)
class ColumnMapping:
    """Declares the semantic role of each column for a model's datasets."""

    model_id: UUID
    target: str | None
    prediction: str | None
    numerical: tuple[str, ...]
    categorical: tuple[str, ...]
    datetime_column: str | None
