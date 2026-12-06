"""Tests for the main window skeleton."""

from __future__ import annotations

import pytest
from PySide6.QtWidgets import QMessageBox
from pytestqt.qtbot import QtBot

from exam_generator import __version__
from exam_generator.ui.main_window import MainWindow


def test_window_title_contains_app_name_and_version(qtbot: QtBot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)

    assert window.windowTitle() == f"Exam Generator {__version__}"
    assert __version__ in window.statusBar().currentMessage()


def test_about_action_shows_about_dialog(qtbot: QtBot, monkeypatch: pytest.MonkeyPatch) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    shown: list[str] = []
    monkeypatch.setattr(QMessageBox, "about", lambda parent, title, text: shown.append(text))

    window.action_about.trigger()

    assert len(shown) == 1
    assert __version__ in shown[0]


def test_quit_action_closes_the_window(qtbot: QtBot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)

    window.action_quit.trigger()

    assert not window.isVisible()
