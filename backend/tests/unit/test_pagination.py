from __future__ import annotations

import pytest

from modelpulse.app.core.constants import MAX_PAGE_LIMIT
from modelpulse.app.core.pagination import Page, PageParams


@pytest.mark.unit
def test_page_params_defaults_are_valid() -> None:
    params = PageParams()
    assert params.offset == 0
    assert 1 <= params.limit <= MAX_PAGE_LIMIT


@pytest.mark.unit
@pytest.mark.parametrize(("limit", "offset"), [(0, 0), (MAX_PAGE_LIMIT + 1, 0), (10, -1)])
def test_page_params_rejects_out_of_bounds(limit: int, offset: int) -> None:
    with pytest.raises(ValueError, match="must be"):
        PageParams(limit=limit, offset=offset)


@pytest.mark.unit
def test_page_holds_items_and_metadata() -> None:
    page: Page[int] = Page(items=(1, 2, 3), total=3, limit=50, offset=0)
    assert page.items == (1, 2, 3)
    assert page.total == 3
