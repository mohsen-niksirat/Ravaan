"""Unit tests for POSIX clipboard command detection."""

from __future__ import annotations

from unittest.mock import patch

from ravan.platform.clipboard_posix import _detect_copy_cmd, _detect_paste_cmd


def test_detect_macos_commands():
    with patch("shutil.which", side_effect=lambda name: f"/usr/bin/{name}"):
        assert _detect_copy_cmd("darwin") == ["pbcopy"]
        assert _detect_paste_cmd("darwin") == ["pbpaste"]


def test_detect_linux_wayland_and_xclip():
    with patch("shutil.which", side_effect=lambda name: f"/usr/bin/{name}" if "wl-" in name else None):
        assert _detect_copy_cmd("linux") == ["wl-copy"]
        assert _detect_paste_cmd("linux") == ["wl-paste", "--no-newline"]

    with patch("shutil.which", side_effect=lambda name: f"/usr/bin/{name}" if name == "xclip" else None):
        assert _detect_copy_cmd("linux") == ["xclip", "-selection", "clipboard"]
        assert _detect_paste_cmd("linux") == ["xclip", "-selection", "clipboard", "-o"]
