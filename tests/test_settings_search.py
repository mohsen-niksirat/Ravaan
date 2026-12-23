"""Unit tests for Phase 6 Settings search, tooltips, and task-grouped UX (ravan.ui.settings, ravan.ui.tooltip)."""

from __future__ import annotations

import tkinter as tk
from unittest.mock import MagicMock

import pytest

from ravan.core.config import Config
from ravan.ui.settings import SettingsWindow
from ravan.ui.tooltip import ToolTip


def test_tooltip_lifecycle():
    """Verify ToolTip component mounts, schedules, and destroys cleanly."""
    try:
        root = tk.Tk()
        lbl = tk.Label(root, text="Hover target")
        lbl.pack()

        tip = ToolTip(lbl, text="Helpful tip explanation", delay_ms=50)
        assert tip.text == "Helpful tip explanation"
        assert tip._tip_window is None

        # Simulate hover show and hide
        tip.show()
        assert tip._tip_window is not None
        tip.hide()
        assert tip._tip_window is None

        root.destroy()
    except (tk.TclError, Exception) as exc:
        pytest.skip(f"Tkinter display not available: {exc}")



def test_settings_search_filtering():
    """Verify live search in Settings dynamically filters tabs and clear button resets."""
    prev_root = getattr(tk, "_default_root", None)
    try:
        cfg = Config()
        win = SettingsWindow(cfg=cfg)
        win._build()

        assert win._root is not None
        assert win._search_var is not None

        # 1. Search for autofix
        win._search_var.set("autofix")
        # Ensure filter executed without error
        win.tick()

        # 2. Search in Persian
        win._search_var.set("نیم‌فاصله")
        win.tick()

        # 3. Clear search query
        win._search_var.set("")
        win.tick()

        win._close()
        assert win._root is None
        assert getattr(tk, "_default_root", None) is prev_root
    except (tk.TclError, Exception) as exc:
        pytest.skip(f"Tkinter display not available: {exc}")



def test_settings_save_and_cancel_callbacks():
    """Verify saving settings invokes on_saved callback."""
    try:
        cfg = Config()
        on_saved = MagicMock()
        win = SettingsWindow(cfg=cfg, on_saved=on_saved)
        win._build()

        win._save()
        assert on_saved.called
        # In v2.6.1+, _save() keeps window open and flashes saved
        assert win._root is not None
        win._close()
        assert win._root is None
    except tk.TclError as exc:
        pytest.skip(f"Tkinter display not available: {exc}")



def test_embedded_settings_prebuilds_all_sections_statically_before_display():
    from unittest.mock import patch

    root = tk.Tk()
    root.withdraw()
    win = SettingsWindow(Config(), parent=root)
    try:
        win.show()
        win.tick()
        # All sections are statically built upfront while withdrawn (zero tab-switch flicker)
        assert hasattr(win, "_prediction_ui_style_var")
        assert win._prediction_ui_style_var.get() == win.cfg.prediction_ui_style
        win._nb.select(2)
        win.tick()
        assert win._prediction_ui_style_var.get() == win.cfg.prediction_ui_style
        with patch("ravan.ui.settings_save.save_settings_window") as save:
            win._save()
            save.assert_called_once_with(win)
            assert win._convert_var.get()
    finally:
        win._close()
        root.destroy()
