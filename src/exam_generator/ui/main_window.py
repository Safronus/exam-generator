"""Main application window (skeleton — features arrive in later phases)."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QLabel, QMainWindow, QMessageBox, QWidget

from exam_generator import __version__
from exam_generator.ui import strings


class MainWindow(QMainWindow):
    """Top-level window of the application."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"{strings.APP_TITLE} {__version__}")
        self.resize(1200, 800)

        placeholder = QLabel(strings.PLACEHOLDER_TEXT)
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        placeholder.setWordWrap(True)
        self.setCentralWidget(placeholder)

        self.action_quit = QAction(strings.ACTION_QUIT, self)
        self.action_quit.setShortcut(QKeySequence.StandardKey.Quit)
        self.action_quit.triggered.connect(self.close)

        self.action_about = QAction(strings.ACTION_ABOUT, self)
        self.action_about.triggered.connect(self.show_about)

        menu_bar = self.menuBar()
        menu_file = menu_bar.addMenu(strings.MENU_FILE)
        menu_file.addAction(self.action_quit)
        menu_help = menu_bar.addMenu(strings.MENU_HELP)
        menu_help.addAction(self.action_about)

        self.statusBar().showMessage(strings.STATUS_VERSION.format(version=__version__))

    def show_about(self) -> None:
        """Show the About dialog."""
        QMessageBox.about(
            self, strings.ACTION_ABOUT, strings.ABOUT_TEXT.format(version=__version__)
        )
