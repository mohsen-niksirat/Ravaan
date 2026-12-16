"""Shared network gate for the desktop app and CLI."""

from __future__ import annotations

import urllib.error
import urllib.request
from threading import Event

_offline = Event()


def set_offline(enabled: bool) -> None:
    if enabled:
        _offline.set()
    else:
        _offline.clear()


def is_offline() -> bool:
    return _offline.is_set()


def open_request(request: urllib.request.Request, *, timeout: float):
    if is_offline():
        raise urllib.error.URLError("Strict offline mode is enabled")
    return urllib.request.urlopen(request, timeout=timeout)
