"""Hardened clipboard helpers for macOS (pbcopy/pbpaste) and Linux (Wayland/X11).

Selects Linux backend based on the active display session (WAYLAND_DISPLAY /
XDG_SESSION_TYPE / DISPLAY), enforces subprocess timeouts, preserves raw UTF-8
(including Persian text, ZWNJ, multiline strings, and trailing newlines), and
returns clear errors when headless or missing tools.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from collections.abc import Mapping
from dataclasses import dataclass

DEFAULT_CLIPBOARD_TIMEOUT = 3.0


@dataclass(frozen=True)
class ClipboardResult:
    ok: bool
    text: str = ""
    error: str = ""
    backend: str = ""


def _linux_session(env: Mapping[str, str]) -> str:
    session_type = env.get("XDG_SESSION_TYPE", "").strip().lower()
    if env.get("WAYLAND_DISPLAY") or session_type == "wayland":
        return "wayland"
    if env.get("DISPLAY") or session_type == "x11":
        return "x11"
    return "headless"


def _detect_copy_cmd(
    platform: str | None = None,
    env: Mapping[str, str] | None = None,
) -> list[str] | None:
    plat = platform or sys.platform
    environ = env if env is not None else os.environ
    if plat == "darwin":
        return ["pbcopy"] if shutil.which("pbcopy") else None
    if plat.startswith("linux"):
        session = _linux_session(environ)
        if session == "wayland":
            if shutil.which("wl-copy"):
                return ["wl-copy"]
            if environ.get("DISPLAY") and shutil.which("xclip"):
                return ["xclip", "-selection", "clipboard"]
            return None
        if session == "x11":
            return ["xclip", "-selection", "clipboard"] if shutil.which("xclip") else None
        return None
    return None


def _detect_paste_cmd(
    platform: str | None = None,
    env: Mapping[str, str] | None = None,
) -> list[str] | None:
    plat = platform or sys.platform
    environ = env if env is not None else os.environ
    if plat == "darwin":
        return ["pbpaste"] if shutil.which("pbpaste") else None
    if plat.startswith("linux"):
        session = _linux_session(environ)
        if session == "wayland":
            if shutil.which("wl-paste"):
                return ["wl-paste", "--no-newline"]
            if environ.get("DISPLAY") and shutil.which("xclip"):
                return ["xclip", "-selection", "clipboard", "-o"]
            return None
        if session == "x11":
            return ["xclip", "-selection", "clipboard", "-o"] if shutil.which("xclip") else None
        return None
    return None


def copy_clipboard_safe(
    text: str,
    *,
    timeout: float = DEFAULT_CLIPBOARD_TIMEOUT,
    platform: str | None = None,
    env: Mapping[str, str] | None = None,
) -> ClipboardResult:
    """Write UTF-8 text to clipboard with timeout and structured error reporting."""
    plat = platform or sys.platform
    environ = env if env is not None else os.environ
    cmd = _detect_copy_cmd(plat, environ)
    if not cmd:
        reason = (
            "No active display session (headless)"
            if plat.startswith("linux") and _linux_session(environ) == "headless"
            else "Clipboard tool not found for this session"
        )
        return ClipboardResult(ok=False, error=reason)
    try:
        res = subprocess.run(
            cmd,
            input=text.encode("utf-8"),
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return ClipboardResult(ok=False, error=f"Clipboard tool timed out ({cmd[0]})", backend=cmd[0])
    except OSError as exc:
        return ClipboardResult(ok=False, error=f"Clipboard tool failed ({cmd[0]}): {exc}", backend=cmd[0])
    if res.returncode != 0:
        err = res.stderr.decode("utf-8", errors="replace").strip() or f"exit {res.returncode}"
        return ClipboardResult(ok=False, error=f"Clipboard copy failed ({cmd[0]}): {err}", backend=cmd[0])
    return ClipboardResult(ok=True, text=text, backend=cmd[0])


def paste_clipboard_safe(
    *,
    timeout: float = DEFAULT_CLIPBOARD_TIMEOUT,
    platform: str | None = None,
    env: Mapping[str, str] | None = None,
) -> ClipboardResult:
    """Read UTF-8 text from clipboard preserving multiline text and ZWNJ."""
    plat = platform or sys.platform
    environ = env if env is not None else os.environ
    cmd = _detect_paste_cmd(plat, environ)
    if not cmd:
        reason = (
            "No active display session (headless)"
            if plat.startswith("linux") and _linux_session(environ) == "headless"
            else "Clipboard tool not found for this session"
        )
        return ClipboardResult(ok=False, error=reason)
    try:
        res = subprocess.run(
            cmd,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return ClipboardResult(ok=False, error=f"Clipboard tool timed out ({cmd[0]})", backend=cmd[0])
    except OSError as exc:
        return ClipboardResult(ok=False, error=f"Clipboard tool failed ({cmd[0]}): {exc}", backend=cmd[0])
    if res.returncode != 0:
        err = res.stderr.decode("utf-8", errors="replace").strip() or f"exit {res.returncode}"
        return ClipboardResult(ok=False, error=f"Clipboard paste failed ({cmd[0]}): {err}", backend=cmd[0])
    try:
        decoded = res.stdout.decode("utf-8")
    except UnicodeDecodeError as exc:
        return ClipboardResult(ok=False, error=f"Invalid UTF-8 in clipboard: {exc}", backend=cmd[0])
    return ClipboardResult(ok=True, text=decoded, backend=cmd[0])


def set_clipboard_text(text: str) -> bool:
    return copy_clipboard_safe(text).ok


def get_clipboard_text() -> str:
    res = paste_clipboard_safe()
    return res.text if res.ok else ""
