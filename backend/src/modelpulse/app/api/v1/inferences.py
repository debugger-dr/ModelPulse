"""Inference and ground-truth ingestion endpoints (API-key authenticated)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from modelpulse.app.api.deps import ServicePrincipalDep, SessionDep
from modelpulse.app.api.schemas.inference import (
    GroundTruthBatchCreate,
    InferenceBatchCreate,
    IngestionResult,
)

router = APIRouter(prefix="/models/{model_id}", tags=["ingestion"])


@router.post("/inferences", response_model=IngestionResult, status_code=status.HTTP_202_ACCEPTED)
async def ingest_inferences(
    model_id: UUID,
    payload: InferenceBatchCreate,
    session: SessionDep,
    principal: ServicePrincipalDep,
) -> IngestionResult:
    """Accept a batch of production inferences."""
    raise NotImplementedError


@router.post("/ground-truth", response_model=IngestionResult, status_code=status.HTTP_202_ACCEPTED)
async def ingest_ground_truth(
    model_id: UUID,
    payload: GroundTruthBatchCreate,
    session: SessionDep,
    principal: ServicePrincipalDep,
) -> IngestionResult:
    """Accept a batch of delayed ground-truth labels."""
    raise NotImplementedError
