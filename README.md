# Exam Generator

[![CI](https://github.com/Safronus/exam-generator/actions/workflows/ci.yml/badge.svg)](https://github.com/Safronus/exam-generator/actions/workflows/ci.yml)
[![CodeQL](https://github.com/Safronus/exam-generator/actions/workflows/codeql.yml/badge.svg)](https://github.com/Safronus/exam-generator/actions/workflows/codeql.yml)
[![License: MIT](https://img.shields.io/github/license/Safronus/exam-generator)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](pyproject.toml)

Desktop app for teachers that keeps a **bank of exam questions** and turns it into
**printable exam papers**: pick questions (by hand or randomly, in many variants),
fill them into your own **Word template** and get ready-to-print **DOCX/PDF** files.
Built with Python and PySide6 (Qt 6); portable builds for **macOS and Windows**.

> **Status: pre-alpha — rewrite in progress.** This repository is a clean rewrite of
> the legacy [Crypto Exam Generator](https://github.com/Safronus/crypto-exam-generator)
> (single-file app, v8.4.7). The skeleton, tooling and portable build are in place;
> features are being ported phase by phase — see [PROGRESS.md](PROGRESS.md).

## Planned features (parity with the legacy app, plus fixes)

- **Question bank** organised as groups → nested subgroups → questions
  (*classic* with points, *bonus* with points for a correct / wrong answer),
  rich-text content, optional image, correct answer and "legendary" student answers
- Tree with filter, drag & drop, move / duplicate / rename, persistent expansion state
- **Trash** with restore, **export history** with a control hash
- **Import** of questions from old exam papers (`.docx`) with duplicate detection
- **Export** into Word templates with placeholders (`<Otázka1>`, `<BONUS1>`,
  `<DatumČas>`, `<PoznamkaVerze>`, `<KontrolniHash>`, `<MaxBody>`, `<MinBody>`)
  keeping the template's fonts, lists and page breaks
- **Batch export** of N randomised variants (no repeated question within a paper),
  conversion to **PDF** via LibreOffice and merging into one print-ready PDF
- Versioned JSON storage — question banks from **all previous versions keep loading**
- Your data stays in a **workspace folder you choose** (never inside the app)

## Installation

### Portable build (no Python needed)

Portable builds are produced locally for each OS (see
[docs/DEVELOPMENT.md](docs/DEVELOPMENT.md#portable-build)):

- **macOS:** unzip `exam-generator-<version>-macos-<arch>.zip` and open
  *Exam Generator.app*. The app is not notarised — on first launch right-click it and
  choose *Open*.
- **Windows:** unzip `exam-generator-<version>-windows-<arch>.zip` and run
  `Exam Generator\Exam Generator.exe` (no installation).

### From source

Requires Python 3.11+.

```bash
pip install "exam-generator @ git+https://github.com/Safronus/exam-generator"
exam-generator
```

PDF export (once implemented) needs [LibreOffice](https://www.libreoffice.org)
installed in its default location.

## Development

```bash
git clone https://github.com/Safronus/exam-generator.git
cd exam-generator
make setup     # venv OUTSIDE the repo (~/.venvs/exam-generator) + dev deps + hooks
make check     # all quality gates
make run       # start the app from source
make build-exe # portable build for the current OS -> dist/*.zip
```

The virtualenv deliberately lives outside the repository (iCloud-synced folders and
venvs don't mix) and is symlinked as `.venv`; override its location with `VENV_HOME`.
Details, Windows instructions and the release process are in
[docs/DEVELOPMENT.md](docs/DEVELOPMENT.md); the design is in
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## License

[MIT](LICENSE) © Safronus
