"""Model-registry endpoints (handlers wired to use cases in Phase 1)."""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status

from modelpulse.app.api.deps import CurrentUserDep, SessionDep
from modelpulse.app.api.schemas.common import PageQuery, Paginated
from modelpulse.app.api.schemas.model import (
    ColumnMappingUpsert,
    ModelCreate,
    ModelRead,
    ModelUpdate,
)

router = APIRouter(prefix="/models", tags=["models"])


@router.post("", response_model=ModelRead, status_code=status.HTTP_201_CREATED)
async def register_model(
    payload: ModelCreate,
    session: SessionDep,
    user: CurrentUserDep,
) -> ModelRead:
    """Register a new model under monitoring."""
    raise NotImplementedError


@router.get("", response_model=Paginated[ModelRead])
async def list_models(
    page: Annotated[PageQuery, Depends()],
    session: SessionDep,
    user: CurrentUserDep,
) -> Paginated[ModelRead]:
    """Return a page of registered models."""
    raise NotImplementedError


@router.get("/{model_id}", response_model=ModelRead)
async def get_model(model_id: UUID, session: SessionDep, user: CurrentUserDep) -> ModelRead:
    """Return a single registered model."""
    raise NotImplementedError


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
