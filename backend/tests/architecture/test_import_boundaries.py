from __future__ import annotations

from pathlib import Path

import pytest

from tests.architecture._inspect import iter_python_files, top_level_imports

PURE_LAYERS = ("core", "domains", "application")
FORBIDDEN_IN_PURE_LAYERS = {
    "fastapi",
    "starlette",
    "sqlalchemy",
    "alembic",
    "evidently",
    "pandas",
    "boto3",
    "botocore",
    "minio",
    "prometheus_client",
    "numpy",
    "scipy",
    "sklearn",
}

_PURE_FILES = [path for layer in PURE_LAYERS for path in iter_python_files(layer)]


@pytest.mark.architecture
@pytest.mark.parametrize("path", _PURE_FILES, ids=[p.name for p in _PURE_FILES])
def test_pure_layers_avoid_frameworks_and_io(path: Path) -> None:
    offending = top_level_imports(path) & FORBIDDEN_IN_PURE_LAYERS
    assert not offending, f"{path} imports forbidden modules: {sorted(offending)}"
