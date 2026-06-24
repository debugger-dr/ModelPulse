from __future__ import annotations

from pathlib import Path

import pytest

from tests.architecture._inspect import internal_layer_imports, iter_python_files

ALLOWED_DEPENDENCIES: dict[str, set[str]] = {
    "core": {"core"},
    "domains": {"core", "domains"},
    "application": {"core", "domains", "application"},
    "infrastructure": {"core", "domains", "infrastructure"},
    "api": {"core", "domains", "application", "infrastructure", "api"},
    "tasks": {"core", "domains", "application", "infrastructure", "tasks"},
}

_FILES = [
    (layer, path)
    for layer in ALLOWED_DEPENDENCIES
    for path in iter_python_files(layer)
]


@pytest.mark.architecture
@pytest.mark.parametrize(
    ("layer", "path"),
    _FILES,
    ids=[f"{layer}:{path.name}" for layer, path in _FILES],
)
def test_layer_only_imports_allowed_layers(layer: str, path: Path) -> None:
    allowed = ALLOWED_DEPENDENCIES[layer]
    imported = internal_layer_imports(path)
    violations = imported - allowed
    assert not violations, f"{path} ({layer}) illegally imports layers: {sorted(violations)}"


@pytest.mark.architecture
def test_application_and_infrastructure_are_independent() -> None:
    for path in iter_python_files("application"):
        assert "infrastructure" not in internal_layer_imports(path), path
    for path in iter_python_files("infrastructure"):
        assert "application" not in internal_layer_imports(path), path
