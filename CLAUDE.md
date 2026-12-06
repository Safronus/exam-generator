# CLAUDE.md — Project rules for AI-assisted development

## Project

Exam Generator — PySide6 desktop app that manages an exam question bank and generates
printable exam papers (DOCX/PDF) from Word templates. Clean rewrite of the legacy
*Crypto Exam Generator* (single 9k-line file) — see `docs/LEGACY_ANALYSIS.md` before
porting any feature; the legacy code is at
`~/Desktop/GitHub Projects/Crypto Exam Generator/main.py` (commit `66114e8`, v8.4.7).
Public repo: https://github.com/Safronus/exam-generator. `src` layout; `core/` is pure
Python (**no Qt imports**, enforced by `tests/test_architecture.py`), `ui/` holds all Qt code.

**Start every session by reading `PROGRESS.md`** (status, decisions, next step) and keep
it updated at the end of every phase step.

## Environment

- The virtualenv lives **outside** the repo (`~/.venvs/exam-generator`), symlinked as
  `.venv`. The repo sits in an iCloud-synced folder — **never create a real venv inside
  the repo**. Bootstrap with `make setup` (or `scripts/setup-venv.sh`).
- Run all tools through the venv: `make …` targets or `.venv/bin/python -m …`.
- Portable build: `make build-exe` (macOS) / `python scripts/build_exe.py` (Windows);
  heavy output goes to `~/.cache/exam-generator/pyinstaller`, only the zip to `dist/`.

## Golden rules

1. **Ask, don't guess.** When requirements are ambiguous, ask the user — they prefer
   deciding themselves (use interactive multiple-choice questions). Communicate with the
   user in Czech; repo content (code, docs, commits) stays English; the app UI is Czech.
2. **Quality gates before every commit:** `make check` (ruff format+lint, mypy strict,
   pytest, vulture) must be green. Fix, don't skip.
3. **Auto commit & push to `main`** after each completed, green change — no need to ask.
   Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `ci:`, `refactor:`, `chore:`),
   English. Never force-push.
4. **Changelog discipline:** every user-visible change adds a bullet under
   `[Unreleased]` in `CHANGELOG.md` — in the same commit.
5. **Docs stay current:** update README / `docs/` / `PROGRESS.md` whenever behaviour,
   commands, structure or decisions change.
6. **Dead code is deleted immediately**, never commented out. `make deadcode` stays clean.
7. **Security:** no secrets in the repo; run `make audit` when dependencies change;
   new dependencies need explicit justification. CodeQL and Dependabot stay enabled.
8. **Tests accompany code:** new features get tests, bug fixes get regression tests.
   Pure logic goes to `core/` so it is testable without Qt.
9. **User data never enters git.** No real questions, templates, generated papers,
   images or history in commits, fixtures, issues or docs — use synthetic data. The
   `forbid-user-data` pre-commit hook is a safety net, not a licence to be careless.
10. **Backward-compatible data.** Any change of the stored format = new
    `schema_version` + migration + synthetic fixture + round-trip test. Files from every
    previous version (including legacy v1 without a version) must keep loading.
11. **Portable builds must keep working** on macOS and Windows: no OS-specific tools
    without a cross-platform path (e.g. no macOS-only `sips`), no data next to the app.
12. **Announce destructive file operations first** (`rm`, `chmod`, overwriting moves,
    `git clean`, …): say exactly what, where and why before running them.

## Release process (SemVer)

1. Move `[Unreleased]` entries into a new `## [X.Y.Z] - YYYY-MM-DD` section in
   `CHANGELOG.md` and update the link references at the bottom.
2. Bump `__version__` in `src/exam_generator/__init__.py` — same commit,
   message `chore(release): vX.Y.Z`.
3. Push, then tag: `git tag -a vX.Y.Z -m "Exam Generator X.Y.Z"` and
   `git push origin vX.Y.Z`.
4. The Release workflow re-runs the gates, verifies tag == `__version__`, builds
   sdist/wheel and publishes the GitHub Release with notes extracted from the changelog.
   **Verify the workflow went green** (`gh run watch`).

## Commands

`make setup | check | fmt | lint | type | test | cov | deadcode | audit | run | build | build-exe | clean`
