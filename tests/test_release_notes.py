"""Tests for the release-notes extraction script (guards the release pipeline)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from scripts.release_notes import extract_section

REPO_ROOT = Path(__file__).parents[1]
SCRIPT = REPO_ROOT / "scripts" / "release_notes.py"

SAMPLE_CHANGELOG = """# Changelog

## [Unreleased]

### Added

- Something new.

## [1.2.0] - 2026-01-02

### Fixed

- A bug.

## [1.1.0] - 2026-01-01

### Added

- First feature.

[Unreleased]: https://example.invalid/compare/v1.2.0...HEAD
[1.2.0]: https://example.invalid/compare/v1.1.0...v1.2.0
"""


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_extract_section_returns_only_the_body() -> None:
    section = extract_section(SAMPLE_CHANGELOG, "1.2.0")

    assert section == "### Fixed\n\n- A bug."


def test_extract_last_section_stops_at_link_references() -> None:
    section = extract_section(SAMPLE_CHANGELOG, "1.1.0")

    assert section == "### Added\n\n- First feature."


def test_extract_missing_version_returns_none() -> None:
    assert extract_section(SAMPLE_CHANGELOG, "9.9.9") is None


def test_cli_prints_section(tmp_path: Path) -> None:
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(SAMPLE_CHANGELOG, encoding="utf-8")

    result = run_script("1.2.0", "--changelog", str(changelog))

    assert result.returncode == 0
    assert "- A bug." in result.stdout
    assert "## [" not in result.stdout


def test_cli_unknown_version_fails(tmp_path: Path) -> None:
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(SAMPLE_CHANGELOG, encoding="utf-8")

    result = run_script("99.99.99", "--changelog", str(changelog))

    assert result.returncode == 1
    assert "not found" in result.stderr
