"""Tests for the SettingsWindow & OverlayWindow visual redesign (Fluent Studio + Neon HUD)."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from unittest.mock import patch

import pytest

from ravan.core.config import VALID_PREDICTION_UI_STYLES, Config, load_config
from ravan.core.events import Candidate, CandidateKind
from ravan.core.i18n import set_locale
from ravan.ui.overlay import CandidateRow, OverlayWindow
from ravan.ui.overlay_widgets import HintBar
from ravan.ui.settings import SettingsWindow
from ravan.ui.theme import get_active_palette, get_prediction_style, get_settings_palette
from ravan.ui.widgets import FluentToggleSwitch


def _find_descendants(widget: tk.Misc, cls: type) -> list[tk.Misc]:
    out: list[tk.Misc] = []
    for ch in widget.winfo_children():
        if isinstance(ch, cls):
            out.append(ch)
        out.extend(_find_descendants(ch, cls))
    return out


def test_defaults_and_styles_preserved() -> None:
    """Visual redesign must NOT change default style ('macos') or remove any style."""
    cfg = Config()
    assert cfg.prediction_ui_style == "macos"
    assert cfg.prediction_layout == "vertical"
    assert cfg.prediction_font_size == 12
    assert cfg.prediction_opacity == pytest.approx(0.95)
    assert cfg.suggestion_accept_enter is False
    assert cfg.quickpick_digits is True
    assert len(VALID_PREDICTION_UI_STYLES) == 12
    assert "neon" in VALID_PREDICTION_UI_STYLES
    assert "macos" in VALID_PREDICTION_UI_STYLES
    # Legacy dark palette bg stays untouched while settings studio uses emerald-slate dark
    assert get_active_palette("dark").bg == "#202124"
    assert get_settings_palette("dark").bg == "#141A1F"


def test_toggle_switch_displays_explicit_on_off_label_and_thumb_position() -> None:
    """Toggle switch indicates state by thumb position AND explicit On/Off text label."""
    set_locale("en")
    root = tk.Tk()
    root.withdraw()
    try:
        pal = get_settings_palette("dark")
        var = tk.BooleanVar(master=root, value=False)
        sw = FluentToggleSwitch(root, text="Sample toggle", variable=var, palette=pal, rtl=False)
        sw.pack()
        root.update_idletasks()

        from ravan.ui.widgets.controls import render_toggle_switch_image

        assert sw._state_lbl.cget("text") == "Off"
        photo_off = sw._photo
        img_off = render_toggle_switch_image(False, False, rtl=False)

        sw._on_click()
        root.update_idletasks()
        assert var.get() is True
        assert sw._state_lbl.cget("text") == "On"
        photo_on = sw._photo
        img_on = render_toggle_switch_image(True, False, rtl=False)

        assert photo_off is not photo_on
        # Thumb sits on the left when Off (x=9) and moves to the right when On (x=30)
        assert img_off.getpixel((9, 11)) != img_on.getpixel((9, 11))
        assert img_off.getpixel((30, 11)) != img_on.getpixel((30, 11))
    finally:
        root.destroy()


def test_settings_grouped_sidebar_footer_and_responsive_prediction_preview() -> None:
    """Verify grouped sidebar, pinned footer in small window, responsive split, and live preview."""
    set_locale("en")
    cfg = Config(ui_language="en", theme_mode="dark")
    win = SettingsWindow(cfg)
    try:
        win.show()
        win.tick()
        assert win._root is not None
        # Force all lazy sections to materialize
        for i in range(len(win._nav_buttons)):
            win._nav_buttons[i].invoke()
            win.tick()

        # 1. Verify grouped sidebar headers exist
        all_labels = [
            str(lbl.cget("text"))
            for lbl in _find_descendants(win._root, tk.Label)
            if lbl.winfo_exists()
        ]
        for group_hdr in ("PREFERENCES", "WORKFLOW", "MORE"):
            assert group_hdr in all_labels

        # 2. Switch to Prediction tab (index 2) and inspect Live preview components
        win._nav_buttons[2].invoke()
        win.tick()
        rows_in_preview = _find_descendants(win._style_preview, CandidateRow)
        hints_in_preview = _find_descendants(win._style_preview, HintBar)
        assert len(rows_in_preview) == 5
        assert len(hints_in_preview) == 1

        # Select Neon HUD without altering Config() class default
        win._prediction_ui_style_var.set("neon")
        win.on_prediction_style_changed()
        win.tick()
        assert win._preview_style_badge.cget("text") == "Neon HUD"
        rows_neon = _find_descendants(win._style_preview, CandidateRow)
        assert rows_neon[0].cget("bg").lower() == "#3b2452"
        assert int(rows_neon[0].cget("highlightthickness")) == 1

        # Changing font size & suggestion_accept_enter live-updates preview widgets
        win._prediction_font_size_var.set(15)
        win._suggestion_accept_enter_var.set(True)
        win.tick()
        hint_bar = _find_descendants(win._style_preview, HintBar)[0]
        hint_texts = [str(w.cget("text")) for w in _find_descendants(hint_bar, tk.Label)]
        assert "Enter" in hint_texts
        assert "1–5" in hint_texts
        assert "Esc" in hint_texts

        win._suggestion_accept_enter_var.set(False)
        win.tick()
        hint_bar2 = _find_descendants(win._style_preview, HintBar)[0]
        hint_texts2 = [str(w.cget("text")) for w in _find_descendants(hint_bar2, tk.Label)]
        assert "Tab" in hint_texts2

        # 3. Verify small window keeps pinned footer inside viewport and stacks Prediction split
        win._root.geometry("720x480+40+40")
        win.tick()
        win._root.update_idletasks()
        win._root.update()
        footer = win._saved_label.master
        win_h = win._root.winfo_height()
        footer_bottom = footer.winfo_y() + footer.winfo_height()
        assert footer.winfo_height() >= 36
        assert footer_bottom <= win_h + 2
    finally:
        win._close()


def test_overlay_rtl_mixed_long_edge_clamping_and_selection_keys() -> None:
    """Verify floating popup RTL/mixed/long text, left keycaps, edge clamping, and selection."""
    set_locale("en")
    cfg = Config(
        ui_language="en",
        theme_mode="dark",
        prediction_ui_style="neon",
        prediction_layout="vertical",
        quickpick_digits=True,
        suggestion_accept_enter=False,
    )
    overlay = OverlayWindow(cfg=cfg)
    try:
        candidates = [
            Candidate("سلام علیکم", 0.96, CandidateKind.COMPLETION),
            Candidate("می‌خواهم با Ravaan v4.3.0 بنویسم", 0.88, CandidateKind.COMPLETION),
            Candidate(
                "پیشنهاد بسیار طولانی برای بررسی عدم بریدگی متن در نزدیک لبه‌های نمایشگر ویندوز",
                0.76,
                CandidateKind.SENTENCE,
            ),
            Candidate("سلامتی", 0.65, CandidateKind.COMPLETION),
            Candidate("سلام دوستان", 0.54, CandidateKind.COMPLETION),
        ]

        # Place near bottom-right corner of mocked 1920x1080 work area to verify clamping
        with patch("ravan.platform.winapi.get_monitor_work_area", return_value=(0, 0, 1920, 1040)):
            accepted: list[str] = []
            overlay.show_predictions(
                candidates,
                x=1910,
                y=1030,
                height=24,
                on_accept=lambda c: accepted.append(c.text),
            )
            overlay.tick()

            w_req = overlay._root.winfo_reqwidth()
            h_req = overlay._root.winfo_reqheight()
            assert overlay.current_x >= 8
            assert overlay.current_y >= 8
            assert overlay.current_x + w_req <= 1920 - 8
            assert overlay.current_y + h_req <= 1040 - 8

            # Verify row 0 is active with distinct bg & border, and badges 1..5 are present
            r0, r1 = overlay._rows[0], overlay._rows[1]
            assert r0.cget("bg") != r1.cget("bg")
            assert int(r0.cget("highlightthickness")) == 1
            assert [overlay._rows[i]._badge.cget("text") for i in range(5)] == ["1", "2", "3", "4", "5"]
            # RTL Persian text right-aligned ('e') while badge is packed on 'left'
            assert str(r0._text.cget("anchor")) == "e"
            assert str(r0._badge.pack_info().get("side")) == "left"

            # Verify selection navigation, quickpick index accept, and Esc hide
            overlay.move_selection(1)
            assert overlay._selected == 1
            picked = overlay.accept_index(3)
            assert picked is not None and picked.text == "سلامتی"

            overlay.show_predictions(candidates, x=300, y=300, height=22)
            assert overlay.visible
            overlay.hide()
            assert not overlay.visible
    finally:
        overlay.destroy()


def test_settings_save_and_reload_roundtrip(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify modified appearance settings save to disk and reload identically."""
    monkeypatch.setenv("APPDATA", str(tmp_path))
    set_locale("en")
    cfg = Config(ui_language="en", theme_mode="dark")
    saved_snapshots: list[Config] = []
    win = SettingsWindow(cfg, on_saved=lambda c: saved_snapshots.append(c))
    try:
        win.show()
        win.tick()
        for i in range(len(win._nav_buttons)):
            win._nav_buttons[i].invoke()
            win.tick()

        win._nav_buttons[2].invoke()
        win.tick()
        win._prediction_ui_style_var.set("neon")
        win.on_prediction_style_changed()
        win._prediction_font_size_var.set(14)
        win._prediction_opacity_var.set(90)
        win._overlay_custom_pos_var.set(True)
        with patch("ravan.ui.settings_save.set_startup"):
            win._save()

        reloaded = load_config()
        assert reloaded.prediction_ui_style == "neon"
        assert reloaded.prediction_font_size == 14
        assert reloaded.prediction_opacity == pytest.approx(0.90)
        assert reloaded.overlay_custom_pos is True
        # Untouched defaults remain intact
        assert reloaded.auto_zwnj_enabled is True
        assert reloaded.suggestion_accept_enter is False
        assert len(saved_snapshots) >= 1
    finally:
        win._close()
    assert get_prediction_style("macos", "dark").name == "macos"


def test_settings_window_does_not_lock_always_on_top() -> None:
    """SettingsWindow must raise to front on open without staying always-on-top over other apps."""
    set_locale("en")
    cfg = Config(ui_language="en", theme_mode="dark")
    win = SettingsWindow(cfg)
    try:
        win.show()
        win.tick()
        assert win._root is not None
        assert not bool(win._root.attributes("-topmost"))

        # Re-invoking show() while open brings it to front once and still clears -topmost
        win.show()
        win.tick()
        assert not bool(win._root.attributes("-topmost"))
    finally:
        win._close()


def test_settings_static_tabs_and_in_place_preview_without_widget_destruction() -> None:
    """Switching tabs or clicking style/preset buttons updates static widgets in-place (zero flicker)."""
    set_locale("en")
    parent = tk.Tk()
    parent.withdraw()
    win = SettingsWindow(Config(ui_language="en", theme_mode="dark"), parent=parent)
    try:
        win.show()
        win.tick()
        # Even when embedded under a parent Tk root, all 10 tabs are statically pre-built
        assert hasattr(win, "_prediction_ui_style_var")
        assert hasattr(win, "_ai_enabled_var")

        win._nav_buttons[2].invoke()
        win.tick()

        stage_before = win._style_preview.winfo_children()[0]
        rows_before = _find_descendants(win._style_preview, CandidateRow)
        hint_before = _find_descendants(win._style_preview, HintBar)[0]
        assert len(rows_before) == 5

        # Switch across multiple styles, color presets, and font sizes
        for style_key in ("neon", "minimal", "classic", "lagoon", "macos"):
            win._prediction_ui_style_var.set(style_key)
            win.on_prediction_style_changed()
            win.tick()
        win.apply_color_preset("#0D1B2A", "#E0E1DD", "#00A8E8", "#1B263B", "#00A8E8")
        win._prediction_font_size_var.set(15)
        win.tick()

        stage_after = win._style_preview.winfo_children()[0]
        rows_after = _find_descendants(win._style_preview, CandidateRow)
        hint_after = _find_descendants(win._style_preview, HintBar)[0]

        assert stage_after is stage_before
        assert hint_after is hint_before
        assert [id(r) for r in rows_after] == [id(r) for r in rows_before]
    finally:
        win._close()
        parent.destroy()


def test_settings_scroll_ux_auto_hide_wheel_guard_and_keyboard_nav() -> None:
    """Verify _ScrollableTab handles wheel scrolling, keyboard nav, auto-hide scrollbar, and top reset."""
    from types import SimpleNamespace

    set_locale("en")
    win = SettingsWindow(Config(ui_language="en", theme_mode="dark"))
    try:
        win.show()
        win.tick()
        assert win._root is not None
        win._root.geometry("960x540+60+60")
        win._root.update_idletasks()
        win._root.update()

        gen_tab = win._tabs_list[0]
        gen_tab.refresh_scrollregion()
        win._root.update_idletasks()
        win._root.update()

        # General tab overflows at height=540 so scrollbar must be visible
        assert gen_tab._can_scroll() is True
        assert gen_tab._sb_visible is True

        # Mousewheel scrolls down smoothly
        ev_down = SimpleNamespace(widget=gen_tab.inner, delta=-120, num=0)
        assert gen_tab.handle_mousewheel(ev_down) == "break"
        pos_after_wheel = gen_tab.canvas.yview()[0]
        assert pos_after_wheel > 0.0

        # Keyboard End / Home / PageUp / PageDown navigate cleanly
        gen_tab.handle_key_scroll("end")
        pos_end = gen_tab.canvas.yview()[0]
        assert pos_end >= pos_after_wheel
        gen_tab.handle_key_scroll("home")
        assert gen_tab.canvas.yview()[0] == pytest.approx(0.0, abs=0.001)

        # Clicking the already active nav button scrolls back to top
        gen_tab.handle_key_scroll("page_down")
        assert gen_tab.canvas.yview()[0] > 0.0
        win._nav_buttons[0].invoke()
        win._root.update_idletasks()
        assert gen_tab.canvas.yview()[0] == pytest.approx(0.0, abs=0.001)

        # Short tab that fits vertically should auto-hide scrollbar when tall enough
        about_tab = win._tabs_list[9]
        win._nav_buttons[9].invoke()
        win._root.geometry("1040x760+60+60")
        win._root.update_idletasks()
        win._root.update()
        about_tab.refresh_scrollregion()
        win._root.update_idletasks()
        win._root.update()
        assert about_tab._sb_visible is False
    finally:
        win._close()



