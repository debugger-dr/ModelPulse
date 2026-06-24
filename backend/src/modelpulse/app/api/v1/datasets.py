"""Reference-dataset endpoints (handlers wired to use cases in Phase 1)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, UploadFile, status

from modelpulse.app.api.deps import CurrentUserDep, SessionDep
from modelpulse.app.api.schemas.dataset import DatasetRead

router = APIRouter(prefix="/models/{model_id}/datasets", tags=["datasets"])


@router.post("/reference", response_model=DatasetRead, status_code=status.HTTP_201_CREATED)
async def register_reference_dataset(
    model_id: UUID,
    file: UploadFile,
    session: SessionDep,
    user: CurrentUserDep,
) -> DatasetRead:
    """Register a reference dataset for a model from an uploaded file."""
    raise NotImplementedError


@router.get("/reference", response_model=DatasetRead)
async def get_active_reference_dataset(
    model_id: UUID,
    session: SessionDep,
    user: CurrentUserDep,
) -> DatasetRead:
    """Return the current reference dataset for a model."""
    raise NotImplementedError
