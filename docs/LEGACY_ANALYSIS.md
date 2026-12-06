# Legacy application analysis — Crypto Exam Generator v8.4.7

Reference for the rewrite: what the old application does, which data formats it
produces (and the new app must keep loading), and which defects must not be ported.

- **Source:** <https://github.com/Safronus/crypto-exam-generator>, commit `66114e8`
  (v8.4.7). Locally: `~/Desktop/GitHub Projects/Crypto Exam Generator/main.py`.
- **Shape:** one file, 9,226 lines (`MainWindow` alone ≈ 5,800 lines), PySide6 +
  python-docx, no tests, no CI. Run from the project folder (`Path.cwd()` is the data root).
- **Line numbers** below refer to that commit, for quick lookup.

## 1. Feature inventory

### Question bank and tree (`MainWindow`, `DnDTree` l. 502)

- Hierarchy **Group → Subgroup (nested to any depth) → Question**. Groups hold only
  subgroups; adding a question to a group puts it into the first subgroup or creates a
  `Default` subgroup.
- Tree columns *Název* and *Typ / body* (`Klasická | 1 b.`, `BONUS | +1.0/0.0 b.`).
  Colours: group `#ff5252`, subgroup `#ff8a80`, classic `#42a5f5`, bonus `#ffea00`,
  image indicator (purple) prepended to the question icon. Legend under the tree.
- Groups/subgroups/questions are **always sorted alphabetically** on refresh
  (questions by type, then title).
- Actions: add group (Ctrl+G) / subgroup (Ctrl+Shift+G) / question (Ctrl+N), rename
  (inline panel or context dialog), duplicate question (suffix ` (kopie)`, funny answers
  not copied), duplicate to another subgroup, bulk duplicate, move selected (questions and
  whole subgroups, with cycle protection), bulk delete to trash, import DOCX into a
  subgroup (context menu).
- Drag & drop with normalisation rules (nothing may be a child of a question; groups stay
  top-level; a top-level subgroup is re-attached to the nearest group). Dropping outside
  the tree asks and moves the items to the trash (l. 528–760).
- **Filter** by title or plain-text content; expands parents of matches and restores the
  pre-filter expansion state when cleared (l. 7454).
- **Expansion state** is preserved across every operation and persisted across restarts
  in `QSettings` under `tree_state/<sha1(project_root)>/questions_expanded`
  (JSON list of `{kind, id}`), restored once after the first show (l. 3692–3902).
  Buttons *Rozbalit vše* / *Sbalit vše* are injected next to the filter.

### Question editor (right panel)

- Title, type (Klasická / BONUS), points (classic, int −999…999), bonus correct / wrong
  (2 decimals), rich text (`QTextEdit`: bold, italic, underline, colour, bullets,
  alignment; indent buttons exist but are **not connected**), correct answer (plain text),
  "funny answers" table (text, date, author, source document) with add/edit/remove.
- Image: file picker (jpg/png/bmp/tif/heic), preview, informative physical size from DPI
  (fallback 96 DPI), export size in cm (default width 14 cm, height from aspect ratio,
  *keep aspect ratio* checkbox). Only the absolute path is stored.
- **Autosave** 1.2 s after any change (rewrites the whole JSON file via `QSaveFile`).

### Export wizard (`ExportWizard`, l. 1212–3260)

1. **Template & paths:** version prefix (default `MůjTest`), test date/time, template file,
   output folder, print (PDF) folder; status indicators; scans the template for
   placeholders. Paths are remembered in `data/export_settings.json`.
2. **Assignment:** *single* mode — assign questions to `OtázkaN` / `BONUSN` slots by hand
   (context menu, "assign selected to free slots", random fill from selected branches
   without repetition), preview of the selected question; *batch* mode — number of copies
   (2–50), classic sources (groups/subgroups with counts, warning when the pool is smaller
   than the number of slots) and optionally specific bonus questions.
3. **Summary & export:** HTML summary (questions, bonus points, grading table), control
   hash, *export PDF* checkbox, progress bar. Generates DOCX(s), registers history,
   converts to PDF via LibreOffice and merges batch PDFs.

### Other tabs and dialogs

- **Historie:** table TYPE (`01x` or `NNx` for a batch) / file / hash (shortened,
  full in tooltip) / timestamp, sorted newest first; delete selected, clear all.
- **Koš (trash):** deleted questions with metadata; restore to the original subgroup if
  it still exists, else to group `Obnovené ze smazaných` / subgroup `Obnovené otázky`;
  delete permanently; empty trash; detail preview.
- **Legendární odpovědi:** read-only tree of questions with funny answers.
- **Startup DB choice** (`QInputDialog` on every start): continue / load another JSON and
  overwrite the working DB / same with a backup *Save as* first (default
  `data/backups/<name>-backup-<YYYYmmdd-HHMMSS>.json`).
- Toolbar *Nahrát DB* (replace groups from a JSON, keeps trash) / *Uložit DB*
  (export groups only to `questions_export_<yyyyMMdd_HHmm>.json`).

## 2. Data formats the new app must load (implicit schema "v1")

### `questions.json` (working question bank)

```jsonc
{
  "groups": [
    { "id": "uuid4", "name": "str",
      "subgroups": [ /* Subgroup */ ] }
  ],
  "trash": [ /* TrashRecord, optional key (missing in old files) */ ]
}
// Subgroup
{ "id": "uuid4", "name": "str", "subgroups": [ /* Subgroup */ ], "questions": [ /* Question */ ] }
// Question (dataclasses.asdict order)
{
  "id": "uuid4",
  "type": "classic" | "bonus",          // legacy code also tolerates int 1 == bonus
  "text_html": "str",                   // full Qt rich-text document (<!DOCTYPE …><html>…)
                                        // or simple <p>…</p> for DOCX-imported questions
  "title": "str",                       // may be empty in old files → derived from HTML
  "points": 1,                          // int; 0 for bonus
  "bonus_correct": 0.0,                 // float, 2 decimals; default 1.0 for bonus
  "bonus_wrong": 0.0,                   // float, penalty (summed into MinBody)
  "created_at": "YYYY-MM-DD HH:MM:SS",
  "correct_answer": "str",              // plain text
  "funny_answers": [ { "text": "str", "author": "str",
                       "date": "dd.MM.yyyy HH:mm" | "dd.MM.yyyy",
                       "source_doc": "absolute path or ''" } ],   // very old files: plain strings
  "image_path": "absolute path or ''",
  "image_width_cm": 0.0,                // 0 = default (14 cm wide)
  "image_height_cm": 0.0,               // 0 = derive from aspect ratio
  "image_keep_aspect": true
}
// TrashRecord
{ "question": { /* Question */ }, "deleted_at": "YYYY-MM-DDTHH:MM:SS",
  "source_group_id": "str", "source_group_name": "str",
  "source_subgroup_id": "str", "source_subgroup_name": "str",
  "source_path": "str"            // written by bulk delete  ─┐ inconsistent keys,
  "source_subgroup_path": "str"   // written by DnD delete   ─┘ both occur in real data
}
```

Loader quirks to replicate: missing `title` → first sentence of the plain text (max 80
chars, prefix `BONUS: ` for bonus); invalid floats fall back to defaults; unknown keys are
ignored. Exported DB files (`questions_export_*.json`) have only `groups` (no `trash`).

### Other files

- `history.json` — list of `{ "filename": str, "hash": str, "date": ISO-8601 }`; batch
  exports are encoded in the file name as `"Balík N verzí: <file>.docx"`.
- `export_settings.json` — `{ templates_dir, output_dir, print_dir, last_template }`
  (absolute paths).

### Legacy data folder layout (`<cwd>/data/`)

| Path | Content |
| --- | --- |
| `questions.json`, `history.json`, `export_settings.json` | see above |
| `Šablony/` | DOCX templates (default `template.docx`) |
| `Vygenerované testy/` | generated DOCX (often in per-course subfolders) |
| `Tisk/` | PDFs for printing |
| `obrázky/` | question images (default picker folder) |
| `Staré písemky/` | old papers, default folder for DOCX import |
| `backups/` | DB backups from the startup dialog |
| `DB otázek/`, `Zkouškové archy/` | user-managed folders (not used by code) |

## 3. Template placeholders and export rules

Placeholders are written as `<Name>` or `{Name}`; names match
`[A-Za-z0-9ÁČĎÉĚÍŇÓŘŠŤÚŮÝŽáčďéěíňóřšťúůýž]+`. Scanned in body paragraphs and tables.

| Placeholder | Value |
| --- | --- |
| `OtázkaN` (N = 1, 2, …) | classic question slot (rich content + image) |
| `BONUSN` | bonus question slot |
| `DatumČas`, `DatumCas`, `DATUMCAS` | `<Czech weekday> dd.MM.yyyy HH:mm`, time rounded to 10 min |
| `PoznamkaVerze`, `POZNAMKAVERZE` | `<prefix>[-<variant>] <test date yyyy-MM-dd>` |
| `KontrolniHash`, `KONTROLNIHASH` | 64-char SHA3-256 hex (see defects) |
| `MaxBody`, `MAXBODY` | `10 + Σ bonus_correct`, 2 decimals |
| `MinBody`, `MINBODY` | `Σ bonus_wrong`, 2 decimals |

Replacement (l. 8279–8753):

- **Block** — a paragraph whose stripped text is exactly one rich placeholder is replaced
  by the question: first HTML paragraph reuses the placeholder paragraph, the rest are
  inserted after it with the same style; every run gets a deep copy of the placeholder
  run's `rPr` and its explicit font size (`w:sz` fallback, then paragraph style) — so font
  family and size come from the template, while bold/italic/underline/colour come from the
  question. Spacing 0 pt; list items get a text prefix (`•\t`, `1.\t`, `a.`, `A.`, `i.`,
  `I.`) with 48 pt left / −24 pt hanging indent. Image follows the text in its own
  centred paragraph (6 pt spacing, width default 14 cm). Page breaks inside the
  placeholder paragraph are preserved.
- **Inline** — any other paragraph containing placeholders is rebuilt from text segments;
  all runs take the style of the run containing the placeholder (the paragraph's other
  formatting is lost). Rich values become runs separated by line breaks.
- Processed parts: body paragraphs, body tables, `header`, `first_page_header`, `footer`,
  `first_page_footer` (even-page headers/footers are not processed).

HTML → paragraphs (`HTMLToDocxParser`, l. 989): handles `p div li ul ol br b strong i em u`,
inline `style` (colour hex/rgb, bold ≥ 600, italic, underline, text-align, margin-left →
indent level per 20 px), ignores `head/style/script/meta/title`, trims empty paragraphs.

File naming: `<prefix>_<yyyy-MM-dd_HHmm>_<unix-ts>.docx`; batch variants
`<stem>_v<i>.docx`; merged PDF `<print dir>/<stem>_merged.pdf`; single PDF moved to the
print dir. PDF conversion: LibreOffice `soffice --headless --convert-to pdf` (60 s
timeout), searched in PATH, `/Applications/LibreOffice.app`, `/usr/bin`, `/usr/local/bin`,
`C:\Program Files[ (x86)]\LibreOffice`. Merge: PyPDF2 → macOS Automator `join.py` →
Ghostscript; individual PDFs are deleted after a successful merge.

Grading table shown in the wizard summary only (not exported): A ⟨9.2; max⟩, B ⟨8.4; 9.2),
C ⟨7.6; 8.4), D ⟨6.8; 7.6), E ⟨6.0; 6.8), F ⟨min; 6.0).

## 4. DOCX import heuristics (l. 7631)

A paragraph starts a new question if (in this order): it starts with manual numbering
`1.`/`1)` → yes; starts with a dash/bullet → no; starts lower-case → no; contains
`Otázka <digit>` → yes; is a Word-numbered level-0 non-bullet item starting with an
upper-case letter and not with `Slovník|Tabulka|Obrázek|Příklad|Body|Poznámka` → yes.
Following paragraphs are appended until the next start. `Otázka N … BONUS` → bonus
question (title prefixed `BONUS: `). Title = first line without manual numbering, max 60
chars. Duplicates = identical `text_html` (whole DB or only the target subgroup, chosen in
a dialog). Plain text only — formatting and images of the source are not imported.

## 5. Defects and smells (do NOT port)

1. Batch export with fewer questions than slots picks **with repetition** → the same
   question can appear twice in one paper (l. 3066–3088).
2. `_generate_docx_from_template` reports errors via message box and **returns
   normally** → the wizard counts the variant as success and writes history.
3. Fallback 9 pt font size never applies: regex `^Otazka\d+$` (no diacritics) vs `Otázka`.
4. `MaxBody` hard-codes a 10-point base and ignores classic question points; the grading
   scale is hard-coded and only shown in the preview.
5. "Control hash" is SHA3 of `timestamp + random salt` — verifies nothing; all variants of
   a batch share it.
6. Trash records use two different keys for the subgroup path (`source_path` vs
   `source_subgroup_path`) → path missing in the trash table for bulk deletes.
7. Funny answers are sorted by their `dd.MM.yyyy` string → wrong chronological order.
8. DOCX import reads numbering formats through private python-docx internals that fail
   silently (always `decimal`); the correct `_read_numbering_map` is never called.
9. Wizard summary shows today's date in the version note, the export uses the test date.
10. `.webp` images are silently skipped in DOCX (python-docx cannot embed them).
11. Alphabetical re-sorting on every refresh discards manual ordering (DnD order).
12. Indent buttons in the editor toolbar are not connected to `_change_indent`.
13. Absolute paths everywhere (images, settings, funny-answer sources) and data root =
    `Path.cwd()` → not portable between machines/OSes; HEIC conversion uses macOS `sips`.
14. Startup DB dialog on every launch; loading another DB overwrites the working file.
15. ~20 dead functions/methods, duplicated definitions (`RootData`, `_clear_editor`,
    `default_root_obj`, restore-target helpers, two trash-delete implementations, two
    bulk-move implementations), broad `except: pass`, `print` instead of logging,
    O(n) recursive lookups by id everywhere, whole-file rewrite on every autosave.

## 6. Behaviour worth keeping

- Tree expansion preservation and only expanding the target branch after an operation.
- Duplicates never carry funny answers; title gets ` (kopie)` when it already exists.
- Restore from trash to the original place, else to a dedicated "restored" folder.
- Template-driven export: the template owns fonts and sizes, content owns emphasis.
- Batch export with progress, merged print-ready PDF, export history with hash.
- Czech UI, dark theme, colour coding of node types.
