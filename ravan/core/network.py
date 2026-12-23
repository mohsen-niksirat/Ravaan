"""Shared network gate for the desktop app and CLI."""

from __future__ import annotations

import urllib.error
import urllib.request
from threading import Event

_offline = Event()
_OFFLINE_MESSAGE = "Strict offline mode is enabled"


def set_offline(enabled: bool) -> None:
    if enabled:
        _offline.set()
    else:
        _offline.clear()


def is_offline() -> bool:
    return _offline.is_set()


class _GuardedResponse:
    """Response proxy that aborts and closes the connection once strict offline is enabled."""

    def __init__(self, response):
        self._response = response

    def _check(self) -> None:
        if is_offline():
            try:
                self._response.close()
            except Exception:  # noqa: BLE001
                pass
            raise urllib.error.URLError(_OFFLINE_MESSAGE)

    def read(self, *args):
        self._check()
        return self._response.read(*args)

    def readline(self, *args):
        self._check()
        return self._response.readline(*args)

    def __iter__(self):
        while True:
            self._check()
            line = self._response.readline()
            if not line:
                return
            yield line

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        self._response.close()
        return False

    def __getattr__(self, name):
        return getattr(self._response, name)


def open_request(request: urllib.request.Request, *, timeout: float):
    if is_offline():
        raise urllib.error.URLError(_OFFLINE_MESSAGE)
    return _GuardedResponse(urllib.request.urlopen(request, timeout=timeout))
