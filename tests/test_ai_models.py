from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

import pytest

from ravan.core.ai_models import list_provider_models


def test_model_list_local_server():
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append((self.path, self.headers.get("Authorization")))
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"data":[{"id":"beta"},{"id":"alpha"},{"id":"beta"},null]}')

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            endpoint = f"http://127.0.0.1:{server.server_port}/v1/"
            assert list_provider_models("custom", endpoint, "example") == ["alpha", "beta"]
            assert seen == [("/v1/models", "Bearer example")]
        finally:
            server.shutdown()
            thread.join()


def test_model_discovery_blocks_missing_key_and_plain_http():
    with pytest.raises(ValueError):
        list_provider_models("custom", "https://example.org", "")
    with pytest.raises(ValueError):
        list_provider_models("custom", "http://example.org", "example")


def test_late_prediction_cannot_replace_current_word():
    from threading import Event

    from ravan.ui.online_requests import OnlineRequests

    gate = Event()
    requests = OnlineRequests()
    try:
        assert requests.request("old", lambda: gate.wait(2) and ["old"]) == []
        requests.request("new", lambda: ["new"])
        gate.set()
        requests.future.result(timeout=3)
        assert not requests.ready("old")
        assert requests.ready("new")
        assert requests.request("new", lambda: []) == ["new"]
        assert not requests.ready("new")
    finally:
        gate.set()
        requests.close()
