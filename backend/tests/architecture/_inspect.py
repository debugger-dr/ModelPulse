"""Shared AST helpers for architecture tests."""

from __future__ import annotations

import ast
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[2] / "src" / "modelpulse" / "app"


def iter_python_files(*layers: str) -> list[Path]:
    roots = [APP_ROOT / layer for layer in layers] if layers else [APP_ROOT]
    return sorted(path for root in roots for path in root.rglob("*.py"))


def top_level_imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    roots: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            roots.add(node.module.split(".")[0])
    return roots


def internal_layer_imports(path: Path) -> set[str]:
    """Return the set of ``modelpulse.app.<layer>`` segments imported by a module."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    layers: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            parts = node.module.split(".")
            if parts[:2] == ["modelpulse", "app"] and len(parts) >= 3:
                layers.add(parts[2])
        elif isinstance(node, ast.Import):
            for alias in node.names:
                parts = alias.name.split(".")
                if parts[:2] == ["modelpulse", "app"] and len(parts) >= 3:
                    layers.add(parts[2])
    return layers
