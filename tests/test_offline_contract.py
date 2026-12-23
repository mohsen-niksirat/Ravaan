"""Offline contract tests (step 0).

Layer 1 evidence only: in-process guards (socket + urllib are patched to record any
attempt). Layer 2 (an installed package run with the network blocked and the process
tree's connection attempts logged) cannot be produced by pytest and is NOT claimed here.
"""

from __future__ import annotations

import socket
import urllib.error
import urllib.request
from unittest.mock import patch

import pytest

from ravan import cli
from ravan.core import network
from ravan.core.network import open_request, set_offline


class FakeResponse:
    status = 200
    headers: dict[str, str] = {}

    def __init__(self, chunks):
        self._chunks = list(chunks)
        self.closed = False

    def read(self, size=-1):
        return self._chunks.pop(0) if self._chunks else b""

    def readline(self):
        return self.read()

    def close(self):
        self.closed = True

    def __iter__(self):
        while self._chunks:
            yield self._chunks.pop(0)


@pytest.fixture(autouse=True)
def _reset_offline():
    set_offline(False)
    yield
    set_offline(False)


@pytest.fixture
def isolated_appdata(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    return tmp_path


@pytest.fixture
def connection_log():
    """Record (and refuse) every socket-level connection attempt."""
    attempts: list[str] = []

    def refuse(*args, **kwargs):
        attempts.append(repr(args[:2]))
        raise OSError("network blocked by test")

    with (
        patch.object(socket.socket, "connect", refuse),
        patch.object(socket, "create_connection", refuse),
        patch.object(urllib.request, "urlopen", refuse),
    ):
        yield attempts


def test_enabling_offline_mid_request_aborts_stream_and_closes_response():
    fake = FakeResponse([b"first", b"second", b"third"])
    with patch("urllib.request.urlopen", return_value=fake):
        resp = open_request(urllib.request.Request("http://localhost:11434/api/generate"), timeout=1)
    assert resp.read(5) == b"first"
    set_offline(True)
    with pytest.raises(urllib.error.URLError):
        resp.read(5)
    assert fake.closed


def test_enabling_offline_mid_stream_stops_line_iteration():
    fake = FakeResponse([b"a\n", b"b\n", b"c\n"])
    with patch("urllib.request.urlopen", return_value=fake):
        resp = open_request(urllib.request.Request("https://example.org/stream"), timeout=1)
    lines = iter(resp)
    assert next(lines) == b"a\n"
    set_offline(True)
    with pytest.raises(urllib.error.URLError):
        next(lines)
    assert fake.closed


def test_core_cli_commands_never_open_a_connection(isolated_appdata, connection_log, capsys):
    commands = [
        ["norm", "سلام  دنیا"],
        ["num", "123"],
        ["convert", "sghl"],
        ["predict", "سل"],
        ["grammar", "در رابطه با پروژه"],
        ["paste", "a b", "--mode", "clean_fa"],
        ["translit", "salam"],
    ]
    for argv in commands:
        assert cli.main(argv) in (0, 1), argv
    capsys.readouterr()
    assert connection_log == []


@pytest.mark.parametrize("strict", [True])
def test_every_online_entry_point_refuses_without_connecting(isolated_appdata, connection_log, strict):
    from ravan.core import ai, ai_models, hub, model_manager, online_predictor, sync, updater

    set_offline(strict)
    assert updater.check_for_updates().get("error")
    assert online_predictor.fetch_google_input_suggestions("salam") == []
    with pytest.raises(urllib.error.URLError):
        ai.list_ollama_models()
    with pytest.raises(urllib.error.URLError):
        ai_models.list_provider_models("ollama", "http://localhost:11434", "")
    ok, _message = ai.probe_provider_connection("ollama", "http://localhost:11434")
    assert ok is False
    assert hub.HubManager(isolated_appdata / "hub").fetch_index(force_refresh=True)
    assert sync.pull_from_gist("synthetic-token", "synthetic-id")["ok"] is False
    with pytest.raises(urllib.error.URLError):
        model_manager.ModelManager(isolated_appdata / "models").download_model("whisper-tiny")
    assert not (isolated_appdata / "models" / "ggml-tiny.bin").exists()
    assert connection_log == []


def test_network_module_exports_guard():
    assert hasattr(network, "open_request")
