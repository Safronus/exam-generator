"""Tests for application bootstrap and CLI arguments."""

from __future__ import annotations

import pytest
from PySide6.QtWidgets import QApplication

from exam_generator import __version__
from exam_generator.app import load_icon, main, parse_args


def test_load_icon_provides_the_bundled_icon(qapp: QApplication) -> None:
    assert not load_icon().isNull()


def test_version_flag_exits_cleanly(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as excinfo:
        parse_args(["--version"])
    assert excinfo.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_unknown_arguments_are_ignored() -> None:
    # A frozen macOS app can receive extra system arguments; they must not crash it.
    parse_args(["-psn_0_12345", "--unknown-flag"])


def test_main_boots_the_application(qapp: QApplication, monkeypatch: pytest.MonkeyPatch) -> None:
    # Don't spin the real event loop; everything up to exec() runs for real.
    monkeypatch.setattr(QApplication, "exec", lambda *args: 0)

    assert main([]) == 0
    assert qapp.applicationName() == "Exam Generator"
    assert qapp.applicationVersion() == __version__
