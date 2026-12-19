"""One in-flight prediction and one replaceable pending request per app."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from ravan.core.network import is_offline


class OnlineRequests:
    def __init__(self):
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="prediction")
        self.future = None
        self.key = None

    def request(self, key, fetch):
        if is_offline():
            self.cancel()
            return []
        if key != self.key:
            self.cancel()
            self.key = key
            self.future = self.pool.submit(fetch)
        if self.future is None or not self.future.done():
            return []
        result = self.future
        self.future = None
        return result.result() if not result.exception() else []

    def ready(self, key):
        return self.key == key and self.future is not None and self.future.done()

    def cancel(self):
        if self.future is not None:
            self.future.cancel()
        self.future = self.key = None

    def close(self):
        self.cancel()
        self.pool.shutdown(wait=False, cancel_futures=True)


def request_key(app):
    return (app._last_key_time, getattr(app, "_current_hwnd", None), app.journal.text())
