"""Authentication endpoints (handlers wired to use cases in Phase 7)."""

from __future__ import annotations

from fastapi import APIRouter

from modelpulse.app.api.deps import SessionDep
from modelpulse.app.api.schemas.auth import TokenRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token", response_model=TokenResponse)
async def issue_token(payload: TokenRequest, session: SessionDep) -> TokenResponse:
    """Exchange user credentials for a signed access token."""
    raise NotImplementedError
