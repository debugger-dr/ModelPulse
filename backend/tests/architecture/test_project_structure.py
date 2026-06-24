from __future__ import annotations

import pytest

from tests.architecture._inspect import APP_ROOT

REQUIRED_PACKAGES = [
    "core/interfaces",
    "domains/models/services",
    "domains/datasets/services",
    "domains/ingestion/services",
    "domains/monitoring/analyzers",
    "domains/monitoring/detectors",
    "domains/monitoring/orchestrators",
    "domains/monitoring/contracts",
    "domains/monitoring/repositories",
    "domains/monitoring/services",
    "domains/alerts/services",
    "application/use_cases",
    "infrastructure/persistence/orm",
    "infrastructure/analyzers",
    "infrastructure/artifact_store",
    "infrastructure/notifiers",
    "api/v1",
    "api/schemas",
]

REQUIRED_MODULES = [
    "core/interfaces/artifact_store.py",
    "core/interfaces/notifier.py",
    "core/interfaces/analyzer.py",
    "core/enums.py",
    "core/constants.py",
    "domains/monitoring/contracts/monitoring_result.py",
    "domains/monitoring/contracts/drift_result.py",
]


@pytest.mark.architecture
@pytest.mark.parametrize("package", REQUIRED_PACKAGES)
def test_required_package_exists(package: str) -> None:
    init_file = APP_ROOT / package / "__init__.py"
    assert init_file.is_file(), f"missing package: {package}"


@pytest.mark.architecture
@pytest.mark.parametrize("module", REQUIRED_MODULES)
def test_required_module_exists(module: str) -> None:
    assert (APP_ROOT / module).is_file(), f"missing module: {module}"
