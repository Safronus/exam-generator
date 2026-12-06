"""Tests for the portable-build helper (pure parts; PyInstaller itself is not run)."""

from __future__ import annotations

from pathlib import Path

import pytest
from scripts import build_exe

REPO_ROOT = Path(__file__).parents[1]


def test_read_version_matches_package() -> None:
    from exam_generator import __version__

    init_file = REPO_ROOT / "src" / "exam_generator" / "__init__.py"
    assert build_exe.read_version(init_file) == __version__


def test_read_version_fails_without_version(tmp_path: Path) -> None:
    init_file = tmp_path / "__init__.py"
    init_file.write_text('"""No version here."""\n', encoding="utf-8")

    with pytest.raises(ValueError, match="__version__ not found"):
        build_exe.read_version(init_file)


@pytest.mark.parametrize(
    ("system", "machine", "expected"),
    [
        ("Darwin", "arm64", "exam-generator-1.0.0-macos-arm64.zip"),
        ("Windows", "AMD64", "exam-generator-1.0.0-windows-amd64.zip"),
    ],
)
def test_archive_name(system: str, machine: str, expected: str) -> None:
    assert build_exe.archive_name("1.0.0", system, machine) == expected


def test_unsupported_os_is_rejected() -> None:
    with pytest.raises(ValueError, match="unsupported operating system"):
        build_exe.os_tag("Plan9")


def test_pyinstaller_args_use_absolute_paths_and_windowed_mode(tmp_path: Path) -> None:
    args = build_exe.pyinstaller_args(REPO_ROOT, tmp_path, "Windows")

    assert args[0].endswith(str(Path("exam_generator") / "__main__.py"))
    assert "--windowed" in args
    assert args[args.index("--name") + 1] == "Exam Generator"
    for flag in ("--distpath", "--workpath", "--specpath", "--paths", "--icon"):
        assert Path(args[args.index(flag) + 1]).is_absolute(), flag
    assert Path(args[args.index("--icon") + 1]).is_file()
    assert "--osx-bundle-identifier" not in args


def test_pyinstaller_args_set_bundle_id_on_macos(tmp_path: Path) -> None:
    args = build_exe.pyinstaller_args(REPO_ROOT, tmp_path, "Darwin")

    assert args[args.index("--osx-bundle-identifier") + 1] == build_exe.BUNDLE_ID


def test_build_output_stays_outside_the_repository() -> None:
    # The repo may live in an iCloud-synced folder; thousands of build files must not.
    assert REPO_ROOT not in build_exe.DEFAULT_BUILD_HOME.parents


@pytest.mark.parametrize(
    ("system", "bundle"),
    [("Darwin", "Exam Generator.app"), ("Windows", "Exam Generator")],
)
def test_bundle_path(tmp_path: Path, system: str, bundle: str) -> None:
    assert build_exe.bundle_path(tmp_path, system) == tmp_path / "dist" / bundle


def test_dry_run_prints_command_without_building(capsys: pytest.CaptureFixture[str]) -> None:
    assert build_exe.main(["--dry-run"]) == 0

    out = capsys.readouterr().out
    assert "PyInstaller" in out
    assert "--windowed" in out
