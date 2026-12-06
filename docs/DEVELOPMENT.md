# Development Guide

## Prerequisites

- Python 3.11+ (developed on 3.13)
- `make`, `git`, and the [GitHub CLI](https://cli.github.com) (`gh`) for releases
- Optional: [LibreOffice](https://www.libreoffice.org) for PDF export (once implemented)

## First-time setup (macOS / Linux)

```bash
git clone https://github.com/Safronus/exam-generator.git
cd exam-generator
make setup                      # or: PYTHON=python3.13 make setup
```

### The venv lives outside the repo (important)

This repository typically sits in an iCloud-synced folder (Desktop/Documents on macOS).
A virtualenv contains tens of thousands of small files that iCloud would try to sync —
slow, wasteful, and a common source of corrupted environments.

`make setup` therefore runs [`scripts/setup-venv.sh`](../scripts/setup-venv.sh), which:

1. creates the real venv at **`~/.venvs/exam-generator`** (outside any synced folder),
2. symlinks it into the repo as **`.venv`** (the symlink is gitignored),
3. so every tool can still use the conventional `.venv/bin/...` paths.

Overrides: `VENV_HOME=/custom/dir make setup`, `PYTHON=python3.13 make setup`.
Never replace the symlink with a real in-repo venv.

## User data never goes into the repository

Question banks, Word templates, generated papers, images and history belong to a
workspace folder **outside** the repo. `.gitignore` blocks `/data/` and `/workspace/`,
and the `forbid-user-data` pre-commit hook rejects `.docx/.pdf/images` and
`questions*.json` / `history.json` / `export_settings.json` anywhere except
`assets/`, `src/exam_generator/resources/` and `tests/fixtures/` (synthetic test data).

## Everyday commands

| Command          | What it does                                     |
| ---------------- | ------------------------------------------------ |
| `make run`       | launch the app from source                       |
| `make fmt`       | auto-format + autofix lint (ruff)                |
| `make check`     | **all quality gates** — run before every commit  |
| `make lint`      | ruff format check + lint                         |
| `make type`      | mypy (strict)                                    |
| `make test`      | pytest (GUI tests offscreen)                     |
| `make cov`       | tests with coverage report (minimum 80 %)        |
| `make deadcode`  | vulture dead-code scan                           |
| `make audit`     | pip-audit vulnerability scan                     |
| `make build`     | build sdist + wheel into `dist/`                 |
| `make build-exe` | portable executable for the current OS           |
| `make clean`     | remove caches and build artifacts in the repo    |

## Portable build

PyInstaller cannot cross-compile, so each OS builds its own portable version with
[`scripts/build_exe.py`](../scripts/build_exe.py) (`--dry-run` prints the command,
`--no-zip` skips the archive, `--build-home DIR` moves the work directory).

- Intermediate output (≈ 100 MB, thousands of files) goes to
  `~/.cache/exam-generator/pyinstaller` — outside the iCloud-synced repo.
- The final archive lands in `dist/` (gitignored):
  - macOS: `exam-generator-<version>-macos-<arch>.zip` containing `Exam Generator.app`
    (zipped with `ditto` to keep Qt framework symlinks). Not signed/notarised: on first
    launch right-click → *Open*.
  - Windows: `exam-generator-<version>-windows-<arch>.zip` containing the folder
    `Exam Generator\` with `Exam Generator.exe` (no installer needed).

### macOS

```bash
make build-exe
# quick check of the built bundle:
"$HOME/.cache/exam-generator/pyinstaller/dist/Exam Generator.app/Contents/MacOS/Exam Generator" --version
```

### Windows (PowerShell, no `make` needed)

> ⚠️ The Windows procedure has not been verified on a Windows machine yet.

```powershell
git clone https://github.com/Safronus/exam-generator.git
cd exam-generator
py -3.13 -m venv "$env:USERPROFILE\.venvs\exam-generator"
$py = "$env:USERPROFILE\.venvs\exam-generator\Scripts\python.exe"
& $py -m pip install --upgrade pip
& $py -m pip install -e ".[dev,portable]"
& $py -m pytest                      # optional: run the tests
& $py scripts\build_exe.py           # -> dist\exam-generator-<version>-windows-amd64.zip
```

The venv is created outside the repository here as well (in case the repo sits in a
OneDrive-synced folder).

## Assets

The application icon is `assets/icon.png` (512×512, used by PyInstaller, converted to
`.icns`/`.ico` automatically thanks to Pillow) and its bundled copy
`src/exam_generator/resources/icon.png` (window/dock icon). Keep both in sync.

The UI language is Czech; all user-facing strings live in
[`src/exam_generator/ui/strings.py`](../src/exam_generator/ui/strings.py) so another
language can be added there (or migrated to Qt translations) later.

## CI

Every push to `main` and every PR runs (`.github/workflows/ci.yml`):

- **lint** — ruff format check, ruff lint, mypy strict, vulture
- **test** — pytest on Ubuntu (3.11, 3.13), macOS (3.13), Windows (3.13), offscreen Qt
- **audit** — pip-audit
- **CodeQL** — static security analysis (also weekly), `codeql.yml`

Dependabot updates Python deps and GitHub Actions weekly. Portable executables are
**not** built in CI (decided: local builds only).

## Release process

1. Make sure `main` is green and the `[Unreleased]` changelog section is complete.
2. Build and smoke-test the portable app on macOS (`make build-exe`); on Windows when a
   machine is available.
3. Move `[Unreleased]` entries into a new `## [X.Y.Z] - YYYY-MM-DD` section; update the
   link references at the bottom of `CHANGELOG.md`.
4. Bump `__version__` in `src/exam_generator/__init__.py`.
5. Commit (`chore(release): vX.Y.Z`) and push.
6. Tag and push the tag:

   ```bash
   git tag -a vX.Y.Z -m "Exam Generator X.Y.Z"
   git push origin vX.Y.Z
   ```

7. The **Release** workflow re-runs all gates, verifies the tag matches `__version__`,
   builds sdist/wheel, extracts the changelog section and publishes the GitHub Release.
   Watch it: `gh run watch`. Optionally attach the portable zips:
   `gh release upload vX.Y.Z dist/exam-generator-X.Y.Z-*.zip`.

Versioning follows [SemVer](https://semver.org): MAJOR = breaking, MINOR = features,
PATCH = fixes.

## Troubleshooting

- **`qt.qpa.plugin: could not load...` in tests/CI** — tests force
  `QT_QPA_PLATFORM=offscreen`; locally you can do the same for headless runs.
- **Broken `.venv` symlink** — re-run `./scripts/setup-venv.sh`.
- **macOS says the app is damaged / from an unidentified developer** — the portable app
  is unsigned; right-click → *Open*, or `xattr -dr com.apple.quarantine "Exam Generator.app"`.
