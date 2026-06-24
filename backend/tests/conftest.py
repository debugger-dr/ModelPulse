from __future__ import annotations

from pathlib import Path

import pytest

APP_ROOT = Path(__file__).resolve().parents[1] / "src" / "modelpulse" / "app"


@pytest.fixture(scope="session")
def app_root() -> Path:
    return APP_ROOT
