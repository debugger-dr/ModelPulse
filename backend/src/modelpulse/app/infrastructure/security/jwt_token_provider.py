"""PyJWT-backed implementation of the token provider port (signing in Phase 7)."""

from __future__ import annotations

from uuid import UUID

from modelpulse.app.core.config import SecuritySettings
from modelpulse.app.core.enums import UserRole
from modelpulse.app.core.security.principals import TokenClaims


class JwtTokenProvider:
    """Issue and verify HS256-signed JWT access tokens."""

    def __init__(self, *, settings: SecuritySettings) -> None:
        """Wire the provider with JWT signing configuration."""
        self._settings = settings

    def issue(self, *, subject: UUID, role: UserRole) -> str:
        """Issue a signed access token for the given subject and role."""
        raise NotImplementedError

    def verify(self, token: str) -> TokenClaims:
        """Decode and validate a token, returning its claims."""
        raise NotImplementedError
