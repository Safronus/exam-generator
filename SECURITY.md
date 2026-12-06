# Security Policy

## Supported versions

Only the latest release receives security fixes.

| Version | Supported |
| ------- | --------- |
| latest  | ✅        |
| older   | ❌        |

## Reporting a vulnerability

Please **do not open a public issue** for security problems. Instead, use GitHub's
private vulnerability reporting:

**[Report a vulnerability](https://github.com/Safronus/exam-generator/security/advisories/new)**

You can expect an initial response within 7 days. Once a fix is released, the report
will be credited in the release notes (unless you prefer otherwise).

## Scope notes

- Exam Generator works with **local files only** and makes no network requests.
- User data (question banks, Word templates, generated exam papers, images, export
  history) lives in a user-chosen workspace folder **outside this repository** and must
  never be committed. A pre-commit hook rejects typical data files; never attach real
  exam content to issues or pull requests — use minimal synthetic examples instead.
- PDF conversion runs the locally installed LibreOffice as a subprocess with an argument
  list (no shell). Opened `.docx` files are parsed with `python-docx`/`lxml`; treat
  documents from untrusted sources with the usual care.
