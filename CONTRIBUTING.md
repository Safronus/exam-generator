# Contributing to Exam Generator

Thanks for your interest! This document describes how to get set up and what a
change needs before it can be merged.

## Setup

```bash
git clone https://github.com/Safronus/exam-generator.git
cd exam-generator
make setup
```

`make setup` creates the virtualenv **outside** the repository (`~/.venvs/exam-generator`,
override with `VENV_HOME`) and symlinks it as `.venv`. This keeps thousands of venv files
out of cloud-synced folders — do not create a real venv inside the repo. Windows setup
without `make` is described in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

## Quality gates

Every change must pass all gates before it lands on `main`:

```bash
make check    # = lint + type + test + deadcode
```

| Command          | What it does                                     |
| ---------------- | ------------------------------------------------ |
| `make fmt`       | auto-format (ruff) and fix lint issues           |
| `make lint`      | ruff format check + lint                         |
| `make type`      | mypy in strict mode                              |
| `make test`      | pytest (GUI tests run offscreen)                 |
| `make cov`       | tests with coverage report                       |
| `make deadcode`  | vulture dead-code scan                           |
| `make audit`     | pip-audit for vulnerable dependencies            |
| `make build-exe` | portable executable for the current OS           |

Pre-commit hooks (installed by `make setup`) run ruff, mypy, vulture, basic hygiene
checks and a **user-data guard** on every commit, so a red commit never reaches CI.

## Conventions

- **Commits:** [Conventional Commits](https://www.conventionalcommits.org) —
  `feat:`, `fix:`, `docs:`, `test:`, `ci:`, `refactor:`, `chore:`. English, imperative.
- **Changelog:** every user-visible change adds a bullet under `[Unreleased]` in
  `CHANGELOG.md` — in the same commit as the change.
- **Architecture:** `core/` stays free of Qt imports (fully unit-testable); all Qt code
  lives in `ui/`. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
- **Data format:** any change to the stored question-bank format bumps the schema
  version and adds a migration plus a fixture test — older files must always load.
- **No user data:** never commit or attach real questions, templates or generated
  papers. Tests use small synthetic fixtures (or build documents on the fly).
- **Dead code:** delete it, don't comment it out. `make deadcode` must stay clean.
- **Dependencies:** prefer the standard library and Qt. A new dependency needs a
  written justification in the PR.

## Tests

- Pure logic → plain pytest modules (no Qt needed).
- GUI behaviour → `pytest-qt` with the offscreen platform (no display needed).
- Bug fixes come with a regression test.
