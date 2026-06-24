"""Persistence port for notification channels."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol
from uuid import UUID

from modelpulse.app.core.interfaces.repository import Repository
from modelpulse.app.domains.alerts.contracts.alert import NotificationChannel


class NotificationChannelRepository(Repository[NotificationChannel], Protocol):
    """Persistence operations for notification channels."""

    async def get_many(self, channel_ids: Sequence[UUID]) -> Sequence[NotificationChannel]:
        """Return the enabled channels matching the given identifiers."""
        ...
