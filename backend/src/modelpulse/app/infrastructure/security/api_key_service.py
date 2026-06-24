"""API-key verification for machine clients (model producers, ingestion services)."""

from __future__ import annotations

from modelpulse.app.core.security.principals import ServicePrincipal


class ApiKeyService:
    """Verify presented API keys and resolve the associated service principal."""

    def verify(self, presented_key: str) -> ServicePrincipal:
        """Resolve a presented API key to a service principal or raise if invalid."""
        raise NotImplementedError
