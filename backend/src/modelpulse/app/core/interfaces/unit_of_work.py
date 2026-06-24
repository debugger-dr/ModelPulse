"""Transactional boundary port.

Application use cases coordinate one or more repositories within a single unit of work so
that multi-step operations commit or roll back atomically.
"""

from __future__ import annotations

from types import TracebackType
from typing import Protocol


class UnitOfWork(Protocol):
    """An atomic transactional scope over one or more repositories."""

    async def __aenter__(self) -> "UnitOfWork":
        """Begin a transactional scope."""
        ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Commit on success or roll back when an exception propagated."""
        ...

    async def commit(self) -> None:
        """Persist all pending changes in the current scope."""
        ...

    async def rollback(self) -> None:
        """Discard all pending changes in the current scope."""
        ...
