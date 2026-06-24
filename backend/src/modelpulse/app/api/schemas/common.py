"""Shared API request/response schemas.

API schemas are Pydantic models kept separate from ORM models and from domain contracts.
They define the platform's external HTTP contract only.
"""

from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

from modelpulse.app.core.constants import DEFAULT_PAGE_LIMIT, MAX_PAGE_LIMIT, MIN_PAGE_LIMIT
from modelpulse.app.core.enums import ErrorCode

ItemT = TypeVar("ItemT")


class PageQuery(BaseModel):
    """Offset pagination query parameters."""

    limit: int = Field(default=DEFAULT_PAGE_LIMIT, ge=MIN_PAGE_LIMIT, le=MAX_PAGE_LIMIT)
    offset: int = Field(default=0, ge=0)


class PageMeta(BaseModel):
    """Pagination metadata accompanying a page of results."""

    total: int
    limit: int
    offset: int


class Paginated(BaseModel, Generic[ItemT]):
    """A page of items together with pagination metadata."""

    items: list[ItemT]
    meta: PageMeta


class ErrorResponse(BaseModel):
    """Uniform error envelope returned for every handled error."""

    error: ErrorCode
    message: str
    details: dict[str, object] = Field(default_factory=dict)
    request_id: str | None = None
