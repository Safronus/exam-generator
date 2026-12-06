# PROGRESS — Exam Generator rewrite

Checkpoint file for resuming work in a new session. Update it at the end of every step.

**Last update:** 2026-12-06 · **Version:** 0.1.0 (unreleased) · **Phase:** 1 done → 2 next

## How to resume

1. Read this file, then `CLAUDE.md`, `docs/ARCHITECTURE.md` and the relevant section of
   `docs/LEGACY_ANALYSIS.md` for the feature being ported.
2. `make setup` (if `.venv` is missing) → `make check` must be green before any change.
3. Legacy reference: `~/Desktop/GitHub Projects/Crypto Exam Generator/main.py`
   (commit `66114e8`); the real legacy workspace is that project's `data/` folder —
   read-only for analysis, **never copy it into this repo**.

## Done

- **Phase 0 — analysis** of the legacy app (feature inventory, data formats, template
  placeholders, import heuristics, 15 defect groups) → `docs/LEGACY_ANALYSIS.md`.
- **Phase 1 — project skeleton** (standard Safronus setup):
  - `src/exam_generator` with Qt-free `core/` and PySide6 `ui/` (placeholder main window,
    Czech strings, dark theme, About dialog), `python -m exam_generator`.
  - Tooling: ruff, mypy strict, pytest + pytest-qt (offscreen), coverage ≥ 80 %, vulture,
    pip-audit, pre-commit incl. `forbid-user-data` guard; venv in `~/.venvs/exam-generator`.
  - Portable build `scripts/build_exe.py` / `make build-exe` — verified on macOS
    (arm64): `.app` starts, `--version` works, zip extracts and runs. Windows: documented
    but **not yet verified** on a Windows machine.
  - CI (Linux/macOS/Windows), CodeQL, Dependabot, release workflow; docs
    (`README`, `ARCHITECTURE`, `DEVELOPMENT`, `CONTRIBUTING`, `SECURITY`, `CLAUDE.md`).
  - Public repo https://github.com/Safronus/exam-generator created and configured
    (topics, wiki/projects off, private vulnerability reporting on).
    CI + CodeQL green on `main` (commit `bba5303`; the audit job upgrades the runner's
    stale setuptools before `pip-audit`).

  - Dependabot PRs #1 (`actions/setup-python` v7) and #2 (12 dependency floors raised,
    e.g. `PySide6>=6.12.1`, `mypy>=2.4.1`) rebased, green and squash-merged.
  - Roadmap issues #3–#7 created for phases 2–6.

## In progress

- Nothing — waiting for the next instruction from the maintainer (phase 2 = issue #3).

## Next phases (proposed order — confirm details with the maintainer first)

Tracked as GitHub issues: phase 2 = #3, phase 3 = #4, phase 4 = #5, phase 5 = #6,
phase 6 = #7 (label `enhancement`).

2. **Core: model + storage** — dataclasses, schema v2 with `schema_version`, migration
   from legacy v1 (both trash path keys, missing titles, string funny answers, absolute →
   workspace-relative paths), atomic save with backup, validation, bank operations
   (add/rename/move/duplicate/delete/trash/restore) with an id index. Fixtures + round-trip.
3. **Core: export** — HTML → paragraph model, DOCX template engine (block/inline,
   styles, lists, images incl. HEIC/WebP conversion, page breaks, tables, headers/footers),
   selection without repetition (+ seed), scoring, naming, history, LibreOffice PDF +
   pypdf merge (macOS + Windows discovery).
4. **Core: DOCX import** — heuristics from the legacy app with the numbering-format bug
   fixed, duplicate detection, preview data.
5. **UI** — main window with tree (model/view, filter, DnD, expansion persistence),
   question editor (rich text incl. working indent), image panel, export wizard, history,
   trash, funny answers, workspace selection.
6. **Parity & switch-over** — local smoke test against a copy of the real workspace,
   manual test checklist, README/user docs, release `v1.0.0`, portable builds for
   macOS + Windows.

## Key decisions (2026-12-06, agreed with the maintainer)

| Topic | Decision |
| --- | --- |
| Name / location | **Exam Generator** — `~/Desktop/GitHub Projects/Exam Generator`, repo `Safronus/exam-generator`, package `exam_generator` |
| Repository | public, MIT licence; standard skeleton from the `new-python-project` skill |
| Storage | JSON + `schema_version`; migrations so **all previous versions keep loading** |
| Features | all legacy features: core + batch export & PDF, DOCX import, funny answers, trash & history |
| Portable build | **local only** (PyInstaller) for macOS and Windows; no executables in CI |
| User data | user-chosen **workspace folder** (can be the legacy `data/`), paths stored relative to it |
| Languages | UI Czech (centralised strings); code, docs and commits English |
| Python | ≥ 3.11 supported, development venv on 3.13 |
| Releases | no release of the bare skeleton; the **first release is the first usable version** |
| Roadmap | phases tracked as GitHub issues #3–#7 plus this file |

## Open questions (ask at the start of the relevant phase)

- Workspace layout: keep legacy Czech folder names, new names, or support both?
- Ordering in the tree: keep alphabetical sorting or allow manual order (DnD)?
- May groups contain questions directly, or keep "only subgroups hold questions"?
- `MaxBody`: keep `10 + bonus` or compute from classic question points? Should the
  grading scale be configurable / exported to the template?
- Control hash: keep a random token, or a verifiable digest of the paper content per variant?
- Rich text storage: keep verbose Qt HTML or normalise to a small HTML subset?
- Startup DB dialog: replace by *File → Open workspace / recent workspaces*?
