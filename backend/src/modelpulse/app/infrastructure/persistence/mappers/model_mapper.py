"""Translation between model ORM rows and domain contracts."""

from __future__ import annotations

from modelpulse.app.domains.models.contracts.model import Model
from modelpulse.app.infrastructure.persistence.orm.model import ModelORM


def to_domain(row: ModelORM) -> Model:
    """Map a persisted model row to its domain contract."""
    return Model(
        id=row.id,
        name=row.name,
        version=row.version,
        task_type=row.task_type,
        status=row.status,
        description=row.description,
        metadata=dict(row.extra_metadata),
        artifact_uri=row.artifact_uri,
        deployed_at=row.deployed_at,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def to_orm(model: Model) -> ModelORM:
    """Map a domain model to a persistable ORM row."""
    return ModelORM(
        id=model.id,
        name=model.name,
        version=model.version,
        task_type=model.task_type,
        status=model.status,
        description=model.description,
        extra_metadata=dict(model.metadata),
        artifact_uri=model.artifact_uri,
        deployed_at=model.deployed_at,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )
