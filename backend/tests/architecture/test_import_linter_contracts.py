from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

_BACKEND_ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.architecture
def test_import_linter_contracts_hold() -> None:
    if shutil.which("lint-imports") is None:
        pytest.skip("import-linter is not installed in this environment")
    result = subprocess.run(
        ["lint-imports"],
        cwd=_BACKEND_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
