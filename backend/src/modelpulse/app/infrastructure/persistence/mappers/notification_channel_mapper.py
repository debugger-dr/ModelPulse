"""Translation between notification-channel ORM rows and domain contracts."""

from __future__ import annotations

from modelpulse.app.domains.alerts.contracts.alert import NotificationChannel
from modelpulse.app.infrastructure.persistence.orm.notification_channel import (
    NotificationChannelORM,
)


def to_domain(row: NotificationChannelORM) -> NotificationChannel:
    """Map a persisted channel row to its domain contract."""
    return NotificationChannel(
        id=row.id,
        channel_type=row.channel_type,
        config={str(key): str(value) for key, value in row.config.items()},
        enabled=row.enabled,
    )


def to_orm(channel: NotificationChannel) -> NotificationChannelORM:
    """Map a domain channel to a persistable ORM row."""
    return NotificationChannelORM(
        id=channel.id,
        channel_type=channel.channel_type,
        config=dict(channel.config),
        enabled=channel.enabled,
    )
