"""Native clipboard helpers for macOS (pbcopy/pbpaste) and Linux (wl-copy/xclip)."""

from __future__ import annotations

import shutil
import subprocess
import sys


def _detect_copy_cmd(platform: str | None = None) -> list[str] | None:
    plat = platform or sys.platform
    if plat == "darwin" and shutil.which("pbcopy"):
        return ["pbcopy"]
    if plat.startswith("linux"):
        if shutil.which("wl-copy"):
            return ["wl-copy"]
        if shutil.which("xclip"):
            return ["xclip", "-selection", "clipboard"]
    return None


def _detect_paste_cmd(platform: str | None = None) -> list[str] | None:
    plat = platform or sys.platform
    if plat == "darwin" and shutil.which("pbpaste"):
        return ["pbpaste"]
    if plat.startswith("linux"):
        if shutil.which("wl-paste"):
            return ["wl-paste", "--no-newline"]
        if shutil.which("xclip"):
            return ["xclip", "-selection", "clipboard", "-o"]
    return None


def set_clipboard_text(text: str) -> bool:
    cmd = _detect_copy_cmd()
    if not cmd:
        return False
    res = subprocess.run(cmd, input=text, text=True, encoding="utf-8", check=False)
    return res.returncode == 0


def get_clipboard_text() -> str:
    cmd = _detect_paste_cmd()
    if not cmd:
        return ""
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=False)
    return res.stdout if res.returncode == 0 else ""
