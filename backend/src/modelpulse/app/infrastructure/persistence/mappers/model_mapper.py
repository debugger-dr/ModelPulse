"""Translation between model ORM rows and domain contracts."""

from __future__ import annotations

from modelpulse.app.domains.models.contracts.model import Model
from modelpulse.app.infrastructure.persistence.orm.model import ModelORM


def to_domain(row: ModelORM) -> Model:
    """Map a persisted model row to its domain contract."""
    raise NotImplementedError


def to_orm(model: Model) -> ModelORM:
    """Map a domain model to a persistable ORM row."""
    raise NotImplementedError
