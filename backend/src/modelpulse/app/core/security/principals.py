"""Authentication value objects and ports.

Concrete JWT and API-key verification lives in the infrastructure layer; the API layer
depends only on these contracts to resolve the calling principal.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID

from modelpulse.app.core.enums import ApiKeyScope, UserRole


@dataclass(frozen=True, slots=True)
class UserPrincipal:
    """An authenticated dashboard user resolved from a JWT."""

    user_id: UUID
    email: str
    role: UserRole


@dataclass(frozen=True, slots=True)
class ServicePrincipal:
    """An authenticated machine client resolved from an API key."""

    api_key_id: UUID
    scopes: frozenset[ApiKeyScope]


@dataclass(frozen=True, slots=True)
class TokenClaims:
    """Decoded JWT claims."""

    subject: UUID
    role: UserRole
    expires_at: datetime


class PasswordHasher(Protocol):
    """Hash and verify user passwords."""

    def hash(self, plaintext: str) -> str:
        """Return a salted hash for ``plaintext``."""
        ...

    def verify(self, plaintext: str, hashed: str) -> bool:
        """Return whether ``plaintext`` matches ``hashed``."""
        ...


class TokenProvider(Protocol):
    """Issue and verify signed access tokens."""

    def issue(self, *, subject: UUID, role: UserRole) -> str:
        """Issue a signed access token for the given subject."""
        ...

    def verify(self, token: str) -> TokenClaims:
        """Decode and validate a token, returning its claims."""
        ...
