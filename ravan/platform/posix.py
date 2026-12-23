"""Cross-platform fallback stubs for macOS (darwin) and Linux.

Provides the same public symbol surface as ``ravan.platform`` on Windows so
core, CLI, and tooling imports remain portable while native Accessibility /
Wayland / X11 backends are built out.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CaretRect:
    x: int = 0
    y: int = 0
    width: int = 0
    height: int = 0


def get_caret_rect() -> CaretRect | None:
    return None


def is_text_caret_active() -> bool:
    return False


@dataclass(frozen=True)
class HookEvent:
    vk_code: int = 0
    flags: int = 0
    scan_code: int = 0
    is_key_down: bool = False
    is_injected: bool = False


class KeyboardHook:
    """No-op keyboard hook placeholder for non-Windows platforms."""

    def __init__(self, callback: Callable[[HookEvent], Any] | None = None) -> None:
        self._callback = callback
        self._running = False

    def start(self) -> None:
        self._running = True

    def stop(self) -> None:
        self._running = False

    @property
    def running(self) -> bool:
        return self._running


def set_popup_visible(visible: bool) -> None:
    _ = visible


def inject_backspaces(count: int) -> None:
    _ = count


def inject_text(text: str) -> None:
    _ = text


def replace_last_n_with(n: int, text: str) -> None:
    _ = (n, text)


def current_language() -> Any:
    return None


def hkl_to_language_info(hkl: int) -> Any:
    _ = hkl
    return None


def foreground_exe() -> str:
    return ""


def window_title() -> str:
    return ""


class SingleInstance:
    """Context-manager stub for non-Windows platforms."""

    def __init__(self, name: str = "Ravaan") -> None:
        self.name = name
        self.acquired = True

    def __enter__(self) -> SingleInstance:
        return self

    def __exit__(self, *args: object) -> None:
        pass


def is_startup_enabled() -> bool:
    return False


def set_startup(enabled: bool) -> bool:
    _ = enabled
    return False
