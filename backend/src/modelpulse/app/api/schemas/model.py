"""Model-registry API schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from modelpulse.app.core.enums import ModelStatus, TaskType


class ModelCreate(BaseModel):
    """Request body to register a new model."""

    name: str = Field(min_length=1, max_length=255)
    version: str = Field(min_length=1, max_length=64)
    task_type: TaskType
    description: str | None = Field(default=None, max_length=1024)
    metadata: dict[str, Any] = Field(default_factory=dict)
    artifact_uri: str | None = Field(default=None, max_length=1024)


class ModelUpdate(BaseModel):
    """Request body to update mutable model fields."""

    status: ModelStatus | None = None
    description: str | None = Field(default=None, max_length=1024)


class ModelRead(BaseModel):
    """Response body describing a registered model."""

    id: UUID
    name: str
    version: str
    task_type: TaskType
    status: ModelStatus
    description: str | None
    metadata: dict[str, Any]
    artifact_uri: str | None
    deployed_at: datetime | None
    created_at: datetime
    updated_at: datetime


class ColumnMappingUpsert(BaseModel):
    """Request body to create or replace a model's column mapping."""

    target: str | None = None
    prediction: str | None = None
    numerical: list[str] = Field(default_factory=list)
    categorical: list[str] = Field(default_factory=list)
    datetime_column: str | None = None


class DeploymentCreate(BaseModel):
    """Request body to record a deployment for a registered model."""

    artifact_uri: str = Field(min_length=1, max_length=1024)
    metadata: dict[str, str] = Field(default_factory=dict)
