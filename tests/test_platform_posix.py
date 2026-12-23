"""Tests verifying POSIX (macOS/Linux) platform adapter parity."""

from __future__ import annotations

import ravan.platform as platform_pkg
from ravan.platform import posix


def test_posix_exports_match_platform_all():
    missing = [name for name in platform_pkg.__all__ if not hasattr(posix, name)]
    assert missing == [], f"Missing POSIX fallback exports: {missing}"


def test_posix_basic_behavior():
    assert posix.get_caret_rect() is None
    assert posix.is_text_caret_active() is False
    assert posix.current_language() is None
    assert posix.hkl_to_language_info(0x0429) is None
    assert posix.foreground_exe() == ""
    assert posix.window_title() == ""
    assert posix.is_startup_enabled() is False
    assert posix.set_startup(True) is False

    hook = posix.KeyboardHook()
    assert not hook.running
    hook.start()
    assert hook.running
    hook.stop()
    assert not hook.running

    with posix.SingleInstance("RavaanTest") as guard:
        assert guard.acquired is True

    posix.set_popup_visible(True)
    posix.inject_backspaces(1)
    posix.inject_text("سلام")
    posix.replace_last_n_with(2, "hi")
