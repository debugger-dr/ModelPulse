"""Generic persistence port.

Domain repository protocols extend this contract with entity-specific queries. Concrete
SQLAlchemy implementations live in the infrastructure layer; nothing in the domain or
application layers depends on the implementation.
"""

from __future__ import annotations

from typing import Protocol, TypeVar
from uuid import UUID

from modelpulse.app.core.pagination import Page, PageParams

EntityT = TypeVar("EntityT")


class Repository(Protocol[EntityT]):
    """CRUD persistence operations for a single aggregate type."""

    async def get(self, entity_id: UUID) -> EntityT | None:
        """Return the entity with the given identifier, or ``None`` if absent."""
        ...

    async def list(self, *, page: PageParams) -> Page[EntityT]:
        """Return a page of entities ordered by the repository's default ordering."""
        ...

    async def add(self, entity: EntityT) -> EntityT:
        """Persist a new entity and return the stored representation."""
        ...

    async def update(self, entity: EntityT) -> EntityT:
        """Persist changes to an existing entity and return the stored representation."""
        ...

    async def delete(self, entity_id: UUID) -> None:
        """Remove the entity with the given identifier."""
        ...
