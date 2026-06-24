"""Framework-agnostic pagination primitives shared by services and repositories."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar

from modelpulse.app.core.constants import DEFAULT_PAGE_LIMIT, MAX_PAGE_LIMIT, MIN_PAGE_LIMIT

ItemT = TypeVar("ItemT")


@dataclass(frozen=True, slots=True)
class PageParams:
    """Offset-based pagination request parameters."""

    limit: int = DEFAULT_PAGE_LIMIT
    offset: int = 0

    def __post_init__(self) -> None:
        """Validate that limit and offset fall within allowed bounds."""
        if not MIN_PAGE_LIMIT <= self.limit <= MAX_PAGE_LIMIT:
            msg = f"limit must be between {MIN_PAGE_LIMIT} and {MAX_PAGE_LIMIT}"
            raise ValueError(msg)
        if self.offset < 0:
            msg = "offset must be non-negative"
            raise ValueError(msg)


@dataclass(frozen=True, slots=True)
class Page(Generic[ItemT]):
    """A single page of results together with total-count metadata."""

    items: tuple[ItemT, ...]
    total: int
    limit: int
    offset: int
