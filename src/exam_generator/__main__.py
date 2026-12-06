"""Module entry point for ``python -m exam_generator`` (also the PyInstaller entry script)."""

from exam_generator.app import main

if __name__ == "__main__":
    raise SystemExit(main())
