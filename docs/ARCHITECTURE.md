# Architecture

> Target design of the rewrite. Items marked **(decided)** were agreed with the
> maintainer; items marked **(proposed)** are the current plan and are confirmed at the
> start of the phase that implements them. Open questions are tracked in
> [PROGRESS.md](../PROGRESS.md). The legacy app is documented in
> [LEGACY_ANALYSIS.md](LEGACY_ANALYSIS.md).

## Layers (decided)

```
┌──────────────────────────── ui/ (PySide6) ────────────────────────────┐
│ main window · question tree (model/view) · editor · export wizard ·   │
│ history · trash · funny answers · dialogs · theme · Czech strings     │
└───────────────────────────────┬────────────────────────────────────────┘
                                │ calls plain Python APIs, never the reverse
┌───────────────────────────── core/ (no Qt) ────────────────────────────┐
│ model · storage (schema versions + migrations) · bank operations ·     │
│ trash · history · workspace · images · export (HTML→DOCX, templates,   │
│ selection, scoring, naming, PDF) · DOCX import                         │
└────────────────────────────────────────────────────────────────────────┘
```

- `core/` must never import PySide6/shiboken6 or `exam_generator.ui` — enforced by
  `tests/test_architecture.py`. Everything testable without a display lives here.
- `ui/` is a thin layer: widgets translate user intent into `core` calls and render the
  results. Qt-specific concerns (QSettings, dialogs, models) stay in `ui/`.
- `app.py` bootstraps Qt (theme, Czech Qt translations, icon) and opens the main window.

## Persistence (decided)

- The question bank stays a **single JSON file** with an explicit `schema_version`.
  A file without the key is the legacy format (**v1**, see LEGACY_ANALYSIS §2).
- Loading runs a **migration chain** `v1 → v2 → … → current`; every format change adds
  a new version, a migration function and a synthetic fixture file per version in
  `tests/fixtures/`, so banks from **all previous versions keep loading**.
- Saving always writes the current version **atomically** (temp file + replace). Before
  the first save that upgrades an older file, the original is kept as a backup.
- Data is validated on load with clear error messages (no silent `except: pass`).

## Workspace (decided)

- All user data lives in a **workspace folder chosen by the user** (e.g. the existing
  legacy `data/` folder); its path is remembered in the OS settings store and can be
  changed at any time. Nothing is stored next to the executable (portable builds).
- Paths inside the bank (images, funny-answer sources) are stored **relative to the
  workspace**, so a workspace can move between macOS and Windows.
- **(proposed)** Recognise the legacy Czech folder names (`Šablony`, `Vygenerované testy`,
  `Tisk`, `obrázky`, `Staré písemky`, `backups`) so a legacy `data/` folder works as a
  workspace without renaming anything.

## Planned core modules (proposed)

| Module | Responsibility |
| --- | --- |
| `core/model.py` | dataclasses: bank, group, subgroup, question, funny answer, trash record |
| `core/storage/` | schema versions, migrations, load/validate/save (atomic) |
| `core/bank_ops.py` | add/rename/move/duplicate/delete with invariants (no cycles, id index) |
| `core/trash.py`, `core/history.py` | trash records & restore, export history |
| `core/workspace.py` | workspace layout, relative ↔ absolute paths, legacy folder names |
| `core/images.py` | size/DPI, aspect ratio, HEIC/WebP → embeddable format (cross-platform) |
| `core/export/html.py` | Qt rich-text HTML → paragraph/run model |
| `core/export/template.py` | placeholder scan and replacement in DOCX (block/inline, styles, lists, images, page breaks, tables, headers/footers) |
| `core/export/selection.py` | slot assignment; random variants **without repetition**, optional seed |
| `core/export/scoring.py`, `naming.py` | points (MaxBody/MinBody), version note, file names |
| `core/export/pdf.py` | LibreOffice discovery (macOS/Windows) + conversion, PDF merge |
| `core/importer/docx.py` | question detection heuristics, numbering formats, duplicates |

Planned third-party dependencies (each justified in the commit that adds it):
`python-docx` (DOCX read/write), `Pillow` + `pillow-heif` (image metadata and
cross-platform HEIC/WebP conversion instead of macOS-only `sips`), `pypdf` (PDF merge).
LibreOffice stays an optional external program for PDF conversion.

## Data flow

- **Editing:** UI action → `bank_ops` mutates the in-memory model → repository saves
  (debounced autosave, atomic) → UI refreshes only the affected tree nodes, keeping the
  expansion state.
- **Export:** wizard collects template + parameters → `selection` builds N variants →
  `template` renders DOCX files → optional `pdf` conversion + merge → `history` records
  the export → UI shows progress and the result (errors propagate as exceptions, never
  counted as success).
- **Import:** DOCX → paragraphs + numbering info → question candidates → duplicate check
  → preview/confirm → `bank_ops` inserts into the target subgroup.

## Testing strategy

- **Core:** plain pytest; DOCX templates are generated on the fly with python-docx in the
  tests and the output is read back and asserted; migrations are tested against one
  synthetic fixture per schema version plus a load → save → load round-trip.
- **UI:** pytest-qt with the offscreen platform (no display needed, runs in CI).
- **Real data:** an optional local smoke test may point at a real workspace through an
  environment variable; it is skipped in CI and real data is **never committed**.
- **Portable build:** `make build-exe` + launch check on macOS before each release;
  Windows build verified manually on a Windows machine.
- Gates (`make check`): ruff format + lint, mypy strict, pytest (coverage ≥ 80 %), vulture.
