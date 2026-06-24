"""Authentication API schemas."""

from __future__ import annotations

from pydantic import BaseModel, EmailStr

from modelpulse.app.core.constants import JWT_TYPE


class TokenRequest(BaseModel):
    """Request body to exchange credentials for an access token."""

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Response body carrying an issued access token."""

    access_token: str
    token_type: str = JWT_TYPE
    expires_in: int
