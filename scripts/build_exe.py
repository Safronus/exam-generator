#!/usr/bin/env python3
"""Build a portable Exam Generator executable for the current OS with PyInstaller.

PyInstaller cannot cross-compile, so run this script on every target OS:

* macOS   -> ``Exam Generator.app``, zipped as
  ``dist/exam-generator-<version>-macos-<arch>.zip``
* Windows -> ``Exam Generator/Exam Generator.exe`` (one folder, no installer),
  zipped as ``dist/exam-generator-<version>-windows-<arch>.zip``

The heavy intermediate output (thousands of files) is written OUTSIDE the
repository (default ``~/.cache/exam-generator/pyinstaller``) because the repo may
live in an iCloud-synced folder; only the final zip is copied into ``dist/``.
"""

from __future__ import annotations

import argparse
import platform
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
APP_NAME = "Exam Generator"
BUNDLE_ID = "io.github.safronus.examgenerator"
DEFAULT_BUILD_HOME = Path.home() / ".cache" / "exam-generator" / "pyinstaller"

_OS_TAGS = {"Darwin": "macos", "Windows": "windows", "Linux": "linux"}


def read_version(init_file: Path) -> str:
    """Return ``__version__`` from the package ``__init__.py`` without importing it."""
    text = init_file.read_text(encoding="utf-8")
    match = re.search(r'^__version__ = "([^"]+)"', text, re.MULTILINE)
    if match is None:
        raise ValueError(f"__version__ not found in {init_file}")
    return match.group(1)


def os_tag(system: str) -> str:
    """Map ``platform.system()`` to the short OS name used in archive names."""
    try:
        return _OS_TAGS[system]
    except KeyError:
        raise ValueError(f"unsupported operating system: {system}") from None


def archive_name(version: str, system: str, machine: str) -> str:
    """File name of the portable zip, e.g. ``exam-generator-0.1.0-macos-arm64.zip``."""
    return f"exam-generator-{version}-{os_tag(system)}-{machine.lower()}.zip"


def pyinstaller_args(repo_root: Path, build_home: Path, system: str) -> list[str]:
    """PyInstaller CLI arguments. All paths are absolute (``--specpath`` would
    otherwise make relative ``--icon`` paths resolve against the spec directory)."""
    src = repo_root / "src"
    args = [
        str(src / "exam_generator" / "__main__.py"),
        "--name",
        APP_NAME,
        "--windowed",
        "--noconfirm",
        "--clean",
        "--distpath",
        str(build_home / "dist"),
        "--workpath",
        str(build_home / "work"),
        "--specpath",
        str(build_home),
        "--paths",
        str(src),
        "--collect-data",
        "exam_generator",
        "--icon",
        str(repo_root / "assets" / "icon.png"),
    ]
    if system == "Darwin":
        args += ["--osx-bundle-identifier", BUNDLE_ID]
    return args


def bundle_path(build_home: Path, system: str) -> Path:
    """Location of the built application bundle (macOS) or folder (Windows/Linux)."""
    dist = build_home / "dist"
    return dist / f"{APP_NAME}.app" if system == "Darwin" else dist / APP_NAME


def make_zip(bundle: Path, target: Path, system: str) -> None:
    """Zip the bundle into *target* (an existing archive is overwritten)."""
    target.parent.mkdir(parents=True, exist_ok=True)
    if system == "Darwin":
        # ditto keeps the symlinks inside the Qt frameworks intact; zipfile would not.
        subprocess.run(
            ["ditto", "-c", "-k", "--sequesterRsrc", "--keepParent", str(bundle), str(target)],
            check=True,
        )
    else:
        shutil.make_archive(
            str(target.with_suffix("")), "zip", root_dir=bundle.parent, base_dir=bundle.name
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the portable executable for this OS.")
    parser.add_argument(
        "--build-home",
        type=Path,
        default=DEFAULT_BUILD_HOME,
        help=f"directory for PyInstaller work/dist output (default: {DEFAULT_BUILD_HOME})",
    )
    parser.add_argument("--no-zip", action="store_true", help="skip creating the zip in dist/")
    parser.add_argument("--dry-run", action="store_true", help="only print the PyInstaller command")
    args = parser.parse_args(argv)

    system = platform.system()
    version = read_version(REPO_ROOT / "src" / "exam_generator" / "__init__.py")
    build_home = args.build_home.expanduser().resolve()
    cmd = [sys.executable, "-m", "PyInstaller", *pyinstaller_args(REPO_ROOT, build_home, system)]

    if args.dry_run:
        print(shlex.join(cmd))
        return 0

    print(f"Building {APP_NAME} {version} for {os_tag(system)} into {build_home}")
    subprocess.run(cmd, check=True, cwd=REPO_ROOT)
    bundle = bundle_path(build_home, system)
    print(f"Application bundle: {bundle}")

    if not args.no_zip:
        target = REPO_ROOT / "dist" / archive_name(version, system, platform.machine())
        make_zip(bundle, target, system)
        print(f"Portable archive:   {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
