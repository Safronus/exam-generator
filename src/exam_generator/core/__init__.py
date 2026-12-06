"""Pure application logic — question bank model, persistence, import and export.

Nothing in this package may import Qt (PySide6). Keeping the domain logic Qt-free
makes it fully unit-testable without a display and reusable from the CLI/tests.
The rule is enforced by ``tests/test_architecture.py``.
"""
