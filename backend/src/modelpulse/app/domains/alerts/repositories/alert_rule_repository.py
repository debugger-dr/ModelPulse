"""Persistence port for alert rules."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol
from uuid import UUID

from modelpulse.app.core.interfaces.repository import Repository
from modelpulse.app.domains.alerts.contracts.alert import AlertRule


class AlertRuleRepository(Repository[AlertRule], Protocol):
    """Persistence operations for alert rules."""

    async def list_enabled_for_model(self, model_id: UUID) -> Sequence[AlertRule]:
        """Return all enabled alert rules for a model."""
        ...
