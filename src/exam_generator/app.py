"""Application bootstrap."""

from __future__ import annotations

import argparse
import sys
from importlib import resources

from PySide6.QtCore import QLibraryInfo, QTranslator
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QApplication

from exam_generator import __version__
from exam_generator.ui import strings
from exam_generator.ui.main_window import MainWindow
from exam_generator.ui.theme import apply_theme

ORGANIZATION = "Safronus"


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse command-line arguments.

    Unknown arguments are ignored on purpose: a frozen macOS app may be launched
    with extra system arguments, which must not crash the GUI.
    """
    parser = argparse.ArgumentParser(prog="exam-generator", description=strings.CLI_DESCRIPTION)
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    namespace, _unknown = parser.parse_known_args(argv)
    return namespace


def load_icon() -> QIcon:
    """The application icon, or an empty icon if the resource is unavailable."""
    icon = QIcon()
    try:
        data = (resources.files("exam_generator.resources") / "icon.png").read_bytes()
    except (FileNotFoundError, ModuleNotFoundError):
        return icon
    pixmap = QPixmap()
    if pixmap.loadFromData(data):
        icon.addPixmap(pixmap)
    return icon


def install_czech(app: QApplication) -> None:
    """Localise Qt's standard dialogs/buttons to Czech when translations exist."""
    translations = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    for name in ("qtbase_cs", "qt_cs"):
        translator = QTranslator(app)
        if translator.load(name, translations):
            app.installTranslator(translator)


def main(argv: list[str] | None = None) -> int:
    parse_args(sys.argv[1:] if argv is None else argv)

    existing = QApplication.instance()
    app = existing if isinstance(existing, QApplication) else QApplication(sys.argv)
    app.setApplicationName(strings.APP_TITLE)
    app.setApplicationVersion(__version__)
    app.setOrganizationName(ORGANIZATION)
    app.setWindowIcon(load_icon())
    apply_theme(app)
    install_czech(app)

    window = MainWindow()
    window.show()
    return app.exec()
