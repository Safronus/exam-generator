"""Architecture guards: layering rules that keep the code base testable."""

from __future__ import annotations

import ast
from pathlib import Path

CORE_DIR = Path(__file__).parents[1] / "src" / "exam_generator" / "core"


def _imported_modules(source: str) -> set[str]:
    modules: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            modules.add(node.module)
    return modules


def test_core_package_exists() -> None:
    assert (CORE_DIR / "__init__.py").is_file()


def test_core_never_imports_qt_or_ui() -> None:
    offenders: list[str] = []
    for path in sorted(CORE_DIR.rglob("*.py")):
        for module in _imported_modules(path.read_text(encoding="utf-8")):
            top = module.split(".")[0]
            if top in {"PySide6", "shiboken6"} or module.startswith("exam_generator.ui"):
                offenders.append(f"{path.relative_to(CORE_DIR)}: {module}")
    assert offenders == [], f"core/ must stay Qt-free: {offenders}"


def test_import_scanner_detects_qt_imports() -> None:
    # Self-test of the guard so it cannot silently pass on a broken scanner.
    source = "import os\nfrom PySide6.QtCore import Qt\nimport shiboken6\n"
    assert {"os", "PySide6.QtCore", "shiboken6"} <= _imported_modules(source)
