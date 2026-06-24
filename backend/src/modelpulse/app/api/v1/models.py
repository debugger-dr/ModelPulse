"""Model-registry endpoints."""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status

from modelpulse.app.api.deps import (
    CurrentUserDep,
    ModelRegistryServiceDep,
    ModelServiceDep,
    SessionDep,
)
from modelpulse.app.api.schemas.common import PageMeta, PageQuery, Paginated
from modelpulse.app.api.schemas.model import (
    ColumnMappingUpsert,
    DeploymentCreate,
    ModelCreate,
    ModelRead,
    ModelUpdate,
)
from modelpulse.app.core.pagination import PageParams
from modelpulse.app.domains.models.contracts.model import Model

router = APIRouter(prefix="/models", tags=["models"])


def _to_read(model: Model) -> ModelRead:
    """Map a domain model to its API representation."""
    return ModelRead(
        id=model.id,
        name=model.name,
        version=model.version,
        task_type=model.task_type,
        status=model.status,
        description=model.description,
        metadata=dict(model.metadata),
        artifact_uri=model.artifact_uri,
        deployed_at=model.deployed_at,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


@router.post("", response_model=ModelRead, status_code=status.HTTP_201_CREATED)
async def register_model(
    payload: ModelCreate,
    service: ModelServiceDep,
    user: CurrentUserDep,
) -> ModelRead:
    """Register a new model under monitoring."""
    model = await service.register(
        name=payload.name,
        version=payload.version,
        task_type=payload.task_type,
        description=payload.description,
        metadata=payload.metadata,
        artifact_uri=payload.artifact_uri,
    )
    return _to_read(model)


@router.get("", response_model=Paginated[ModelRead])
async def list_models(
    page: Annotated[PageQuery, Depends()],
    service: ModelServiceDep,
    user: CurrentUserDep,
) -> Paginated[ModelRead]:
    """Return a page of registered models."""
    result = await service.list(page=PageParams(limit=page.limit, offset=page.offset))
    return Paginated[ModelRead](
        items=[_to_read(model) for model in result.items],
        meta=PageMeta(total=result.total, limit=result.limit, offset=result.offset),
    )


@router.get("/{model_id}", response_model=ModelRead)
async def get_model(
    model_id: UUID,
    service: ModelServiceDep,
    user: CurrentUserDep,
) -> ModelRead:
    """Return a single registered model."""
    return _to_read(await service.get(model_id))


@router.post("/{model_id}/deployment", response_model=ModelRead)
async def record_deployment(
    model_id: UUID,
    payload: DeploymentCreate,
    registry: ModelRegistryServiceDep,
    user: CurrentUserDep,
) -> ModelRead:
    """Record a deployment, making the model servable from an artifact."""
    model = await registry.record_deployment(
        model_id=model_id,
        artifact_uri=payload.artifact_uri,
        metadata=payload.metadata,
    )
    return _to_read(model)


@router.patch("/{model_id}", response_model=ModelRead)
async def update_model(
    model_id: UUID,
    payload: ModelUpdate,
    session: SessionDep,
    user: CurrentUserDep,
) -> ModelRead:
    """Update mutable fields of a registered model."""
    raise NotImplementedError


@router.put("/{model_id}/column-mapping", status_code=status.HTTP_204_NO_CONTENT)
async def upsert_column_mapping(
    model_id: UUID,
    payload: ColumnMappingUpsert,
    session: SessionDep,
    user: CurrentUserDep,
) -> None:
    """Create or replace a model's column mapping."""
    raise NotImplementedError
