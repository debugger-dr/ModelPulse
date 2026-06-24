"""Passlib-backed implementation of the password hasher port (bcrypt in Phase 7)."""

from __future__ import annotations


class BcryptPasswordHasher:
    """Hash and verify passwords using bcrypt."""

    def hash(self, plaintext: str) -> str:
        """Return a salted bcrypt hash for ``plaintext``."""
        raise NotImplementedError

    def verify(self, plaintext: str, hashed: str) -> bool:
        """Return whether ``plaintext`` matches ``hashed``."""
        raise NotImplementedError
