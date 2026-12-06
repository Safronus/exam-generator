# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Project skeleton for the rewrite of the legacy *Crypto Exam Generator*: `src` layout
  with a Qt-free `core/` and a PySide6 `ui/` layer, Czech UI strings, dark theme and a
  placeholder main window (*Help → About*).
- Local portable build for macOS and Windows (`make build-exe` /
  `python scripts/build_exe.py`) producing a zipped `.app` / `.exe` folder via PyInstaller.
- Quality tooling: ruff, mypy (strict), pytest + pytest-qt, vulture, pip-audit,
  pre-commit (including a guard against committing user data).
- CI on Linux/macOS/Windows, CodeQL scanning, Dependabot updates and automated
  GitHub Releases from `vX.Y.Z` tags with changelog-driven notes.

[Unreleased]: https://github.com/Safronus/exam-generator/commits/main
