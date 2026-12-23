"""Unit tests for hardened POSIX clipboard selection, errors, timeouts, and UTF-8."""

from __future__ import annotations

import subprocess
from unittest.mock import MagicMock, patch

from ravan.platform.clipboard_posix import (
    _detect_copy_cmd,
    _detect_paste_cmd,
    copy_clipboard_safe,
    paste_clipboard_safe,
)


def test_detect_macos_commands():
    with patch("shutil.which", side_effect=lambda name: f"/usr/bin/{name}"):
        assert _detect_copy_cmd("darwin", {}) == ["pbcopy"]
        assert _detect_paste_cmd("darwin", {}) == ["pbpaste"]


def test_detect_linux_respects_session_and_headless():
    with patch("shutil.which", side_effect=lambda name: f"/usr/bin/{name}"):
        # Headless must NOT pick a tool even if installed
        assert _detect_copy_cmd("linux", {}) is None
        assert _detect_paste_cmd("linux", {}) is None

        # Wayland session prefers wl-copy/wl-paste
        wl_env = {"WAYLAND_DISPLAY": "wayland-0"}
        assert _detect_copy_cmd("linux", wl_env) == ["wl-copy"]
        assert _detect_paste_cmd("linux", wl_env) == ["wl-paste", "--no-newline"]

        # X11 session picks xclip even when wl-copy exists
        x11_env = {"DISPLAY": ":0", "XDG_SESSION_TYPE": "x11"}
        assert _detect_copy_cmd("linux", x11_env) == ["xclip", "-selection", "clipboard"]
        assert _detect_paste_cmd("linux", x11_env) == ["xclip", "-selection", "clipboard", "-o"]


def test_headless_returns_clear_error():
    res_copy = copy_clipboard_safe("سلام", platform="linux", env={})
    res_paste = paste_clipboard_safe(platform="linux", env={})
    assert not res_copy.ok and "headless" in res_copy.error.lower()
    assert not res_paste.ok and "headless" in res_paste.error.lower()


def test_timeout_and_decode_error_are_reported():
    with (
        patch("shutil.which", return_value="/usr/bin/wl-copy"),
        patch("subprocess.run", side_effect=subprocess.TimeoutExpired("wl-copy", 1.0)),
    ):
        res = copy_clipboard_safe("متن", timeout=1.0, platform="linux", env={"WAYLAND_DISPLAY": "wayland-0"})
        assert not res.ok and "timed out" in res.error.lower()

    bad = MagicMock(returncode=0, stdout=b"\xff\xfe", stderr=b"")
    with (
        patch("shutil.which", return_value="/usr/bin/wl-paste"),
        patch("subprocess.run", return_value=bad),
    ):
        res = paste_clipboard_safe(platform="linux", env={"WAYLAND_DISPLAY": "wayland-0"})
        assert not res.ok and "utf-8" in res.error.lower()


def test_utf8_persian_zwnj_multiline_roundtrip():
    sample = "سلام می‌روم\nخط دوم\n"
    seen = {}

    def fake_run(cmd, input=None, **kwargs):
        if input is not None:
            seen["bytes"] = input
            return MagicMock(returncode=0, stdout=b"", stderr=b"")
        return MagicMock(returncode=0, stdout=seen["bytes"], stderr=b"")

    with (
        patch("shutil.which", return_value="/usr/bin/xclip"),
        patch("subprocess.run", side_effect=fake_run),
    ):
        env = {"DISPLAY": ":0", "XDG_SESSION_TYPE": "x11"}
        c = copy_clipboard_safe(sample, platform="linux", env=env)
        p = paste_clipboard_safe(platform="linux", env=env)
        assert c.ok and p.ok
        assert p.text == sample
