"""Tests for standalone `--editor` flag decoupling from RavanApp and Win32 hooks."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from ravan import __main__ as main_mod


def test_editor_flag_opens_offline_editor_without_global_hook():
    fake_root = MagicMock()
    fake_win = MagicMock()
    with (
        patch("tkinter.Tk", return_value=fake_root),
        patch("ravan.core.config.load_config", return_value=MagicMock(strict_offline=True)),
        patch("ravan.ui.offline_editor.open_editor", return_value=fake_win) as mock_open,
        patch("ravan.platform.singleinstance.SingleInstance") as mock_guard,
    ):
        rc = main_mod.main(["--editor"])
    assert rc == 0
    mock_open.assert_called_once()
    mock_guard.assert_not_called()
    fake_root.mainloop.assert_called_once()
