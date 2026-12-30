"""Tests for TinyASR integration (Phases 1–3: model, FFI parsing, streaming/VAD, SRT)."""

from __future__ import annotations

import gzip
import hashlib
import json
import struct
import wave
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from ravan.core.config import Config, config_from_dict, config_to_dict
from ravan.core.model_manager import VOICE_MODELS, ModelManager
from ravan.core.tinyasr import (
    SILERO_VAD_FILENAME,
    TinyASRSession,
    TinyASRTranscript,
    WordTiming,
    format_srt_timestamp,
    format_words_as_srt,
    join_word_timings,
    parse_file_words,
    parse_session_events,
    pcm16_to_float32_array,
    resolve_tinyasr_lang,
)
from ravan.core.voice import VoiceEngine, VoiceState, postprocess_dictation
from ravan.core.voice_file import export_local_audio_srt, transcribe_local_file_detailed
from ravan.core.voice_post import recommend_voice_model


def _make_wav_file(path: Path, pcm: bytes) -> Path:
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(pcm)
    return path


def _fake_http_resp(data: bytes) -> MagicMock:
    resp = MagicMock()
    resp.headers = {"Content-Length": str(len(data))}
    resp.read.side_effect = [data, b""]
    resp.__enter__.return_value = resp
    resp.__exit__.return_value = False
    return resp


def test_tinyasr_catalog_specs_and_recommendation() -> None:
    by_id = {s.model_id: s for s in VOICE_MODELS}
    assert "tinyasr-en-fa" in by_id and "tinyasr-fa" in by_id
    en_fa = by_id["tinyasr-en-fa"]
    assert en_fa.backend == "tinyasr" and en_fa.compressed and en_fa.requires_vad
    assert en_fa.runtime_filename == "en-fa.tzf"
    assert len(en_fa.sha256) == 64 and en_fa.size_mb == 29
    assert by_id["tinyasr-fa"].size_mb == 34

    assert recommend_voice_model(4.0, tinyasr_available=True) == "tinyasr-en-fa"
    assert recommend_voice_model(2.0, tinyasr_available=False) == "whisper-tiny"
    assert recommend_voice_model(8.0, tinyasr_available=False) == "whisper-small"


def test_model_manager_downloads_decompresses_tzf_and_vad(tmp_path: Path) -> None:
    raw_tzf = b"TZF7-FAKE-WEIGHTS" * 16
    raw_vad = b"ONNX-FAKE-VAD" * 8
    gz_tzf = gzip.compress(raw_tzf)
    gz_vad = gzip.compress(raw_vad)
    tzf_sha = hashlib.sha256(gz_tzf).hexdigest()
    vad_sha = hashlib.sha256(gz_vad).hexdigest()

    mgr = ModelManager(base_dir=tmp_path)
    spec = mgr.get_spec("tinyasr-en-fa")
    patched_spec = type(spec)(**{**spec.__dict__, "sha256": tzf_sha})

    def _fake_open(req, timeout=30.0):
        return _fake_http_resp(gz_vad if "silero_vad" in req.full_url else gz_tzf)

    with (
        patch.object(mgr, "get_spec", return_value=patched_spec),
        patch("ravan.core.model_manager.open_request", side_effect=_fake_open),
        patch("ravan.core.tinyasr.open_request", side_effect=_fake_open),
        patch("ravan.core.tinyasr.SILERO_VAD_GZ_SHA256", vad_sha),
    ):
        out = mgr.download_model("tinyasr-en-fa")

    assert out == tmp_path / "en-fa.tzf"
    assert out.read_bytes() == raw_tzf
    assert (tmp_path / SILERO_VAD_FILENAME).read_bytes() == raw_vad
    assert not list(tmp_path.glob("*.part"))
    assert mgr.is_installed("tinyasr-en-fa") is True


def test_resolve_lang_and_pcm16_conversion() -> None:
    # TinyASR API v10 requires exactly one language code
    assert resolve_tinyasr_lang("tinyasr-en-fa", "auto", ("en", "fa")) == "fa"
    assert resolve_tinyasr_lang("tinyasr-en-fa", "en", ("en", "fa")) == "en"
    assert resolve_tinyasr_lang("tinyasr-fa", "en") == "fa"
    assert resolve_tinyasr_lang("tinyasr-en-fa", "", ("en", "fa")) == "fa"

    pcm = struct.pack("<hhhh", 0, 16384, -32768, 32767)
    arr, count = pcm16_to_float32_array(pcm)
    assert count == 4
    assert arr[0] == pytest.approx(0.0)
    assert arr[1] == pytest.approx(0.5, abs=1e-4)
    assert arr[2] == pytest.approx(-1.0)
    assert arr[3] == pytest.approx(32767 / 32768.0, abs=1e-4)


def test_session_event_parsing_and_transcript_state() -> None:
    ev_json = json.dumps([
        {"type": "partial", "open": [{"text": "سلام", "start": 0.1, "end": 0.4}], "tail": [{"text": "خوب", "start": 0.5, "end": 0.8}]},
        {"type": "eou", "at": 0.9, "p": 0.35},
    ])
    tr = TinyASRTranscript()
    assert tr.apply_events(parse_session_events(ev_json)) is False
    assert tr.partial_text == "سلام خوب"

    ev_json_2 = json.dumps([
        {"type": "commit", "words": [{"text": "سلام،", "start": 0.1, "end": 0.4}, {"text": "خوبی؟", "start": 0.5, "end": 0.9}]},
        {"type": "eou", "at": 1.1, "p": 0.92},
    ])
    assert tr.apply_events(parse_session_events(ev_json_2)) is True
    assert tr.eou_triggered is True
    assert tr.committed_text == "سلام، خوبی؟"

    # replace event (from optional tinypar) replaces all committed words
    ev_replace = json.dumps([
        {"type": "replace", "words": [
            {"text": "سلام.", "start": 0.1, "end": 0.4},
            {"text": "\n\n", "start": 0.4, "end": 0.4, "join": True},
            {"text": "چطوری؟", "start": 1.0, "end": 1.4},
        ]}
    ])
    tr.apply_events(parse_session_events(ev_replace))
    assert tr.committed_text == "سلام.\n\nچطوری؟"


def test_file_words_and_srt_export_with_persian_postprocess() -> None:
    raw_words = parse_file_words(json.dumps([
        {"text": "مي", "start": 0.0, "end": 0.2},
        {"text": "روم", "start": 0.22, "end": 0.55},
        {"text": "خانه.", "start": 0.6, "end": 1.1},
        {"text": "كتاب", "start": 2.3, "end": 2.6},
        {"text": "ها", "start": 2.62, "end": 2.9},
        {"text": "را", "start": 2.95, "end": 3.1},
        {"text": "آوردم.", "start": 3.15, "end": 3.7},
    ]))
    assert format_srt_timestamp(3723.456) == "01:02:03,456"
    assert join_word_timings([WordTiming("سلام", 0, 0.3), WordTiming("،", 0.3, 0.35), WordTiming("دوست", 0.4, 0.7)]) == "سلام، دوست"

    srt = format_words_as_srt(raw_words, postprocess=postprocess_dictation)
    assert "1\n00:00:00,000 --> 00:00:01,100\nمی‌روم خانه." in srt
    assert "2\n00:00:02,300 --> 00:00:03,700\nکتاب‌ها را آوردم." in srt


def test_voice_engine_tinyasr_streaming_and_eou_autostop(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    dll = tmp_path / "tinyasr.dll"
    dll.write_bytes(b"MZ")
    (tmp_path / "en-fa.tzf").write_bytes(b"tzf")
    (tmp_path / SILERO_VAD_FILENAME).write_bytes(b"vad")
    monkeypatch.setenv("RAVAAN_TINYASR_DLL", str(dll))

    class FakeLib:
        def __init__(self) -> None:
            self.calls = 0

        def tinyasr_session_push(self, _h, _buf, _n):
            self.calls += 1
            if self.calls == 1:
                return json.dumps([
                    {"type": "partial", "open": [{"text": "مي", "start": 0.0, "end": 0.2}, {"text": "روم", "start": 0.2, "end": 0.5}], "tail": []}
                ]).encode("utf-8")
            return json.dumps([
                {"type": "commit", "words": [{"text": "مي روم.", "start": 0.0, "end": 0.6}]},
                {"type": "eou", "at": 0.9, "p": 0.95},
            ]).encode("utf-8")

        def tinyasr_session_finish(self, _h):
            return b"[]"

        def tinyasr_session_free(self, _h):
            pass

    class FakeModel:
        languages = ("en", "fa")

        def start_session(self, lang: str):
            return TinyASRSession(FakeLib(), object(), lang)

        def close(self) -> None:
            pass

    eou_events: list[int] = []
    mgr = ModelManager(base_dir=tmp_path)
    engine = VoiceEngine(
        model_name="tinyasr-en-fa",
        language="auto",
        mode="offline",
        model_manager=mgr,
        auto_stop_on_eou=True,
        streaming_preview=True,
        on_eou_callback=lambda: eou_events.append(1),
    )
    assert engine.backend_name == "tinyasr"

    with patch("ravan.core.tinyasr_backend.TinyASRModel", return_value=FakeModel()):
        assert engine.start_recording() is True
        engine.record_chunk(b"\x00\x08" * 400)
        assert "روم" in engine.partial_transcript
        assert eou_events == []

        engine.record_chunk(b"\x00\x00" * 400)
        assert eou_events == [1]

        final = engine.stop_recording_and_transcribe()
        assert final == "می‌روم."
        assert len(engine.last_words) == 1
        assert engine.state == VoiceState.IDLE
        assert engine._audio_buffer.getvalue() == b""


def test_offline_srt_export_and_config_roundtrip(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    wav_path = _make_wav_file(tmp_path / "sample.wav", b"\x00\x04" * 8000)
    srt_path = tmp_path / "sample.srt"
    dll = tmp_path / "tinyasr.dll"
    dll.write_bytes(b"MZ")
    (tmp_path / "en-fa.tzf").write_bytes(b"tzf")
    (tmp_path / SILERO_VAD_FILENAME).write_bytes(b"vad")
    monkeypatch.setenv("RAVAAN_TINYASR_DLL", str(dll))

    words = [
        WordTiming("سلام", 0.0, 0.4),
        WordTiming("دنیا.", 0.45, 0.9),
    ]

    with patch("ravan.core.voice_file.VoiceEngine") as mock_ve_cls:
        inst = mock_ve_cls.return_value
        inst.backend_name = "tinyasr"
        inst.last_error = ""
        inst.last_words = words
        inst._run_local_asr.return_value = "سلام دنیا."

        detail = transcribe_local_file_detailed(str(wav_path), "tinyasr-en-fa", "fa")
        assert detail.ok is True and detail.srt.startswith("1\n00:00:00,000 --> 00:00:00,900\nسلام دنیا.")

        exported = export_local_audio_srt(str(wav_path), "tinyasr-en-fa", "fa", str(srt_path))
        assert exported.ok is True and srt_path.is_file()
        assert "سلام دنیا." in srt_path.read_text(encoding="utf-8")

    # Config persistence for new streaming/VAD toggles
    cfg = Config(voice_model_id="tinyasr-en-fa", voice_streaming_preview=False, voice_auto_stop_eou=True)
    loaded = config_from_dict(config_to_dict(cfg))
    assert loaded.voice_model_id == "tinyasr-en-fa"
    assert loaded.voice_streaming_preview is False
    assert loaded.voice_auto_stop_eou is True


def test_waveform_pill_streaming_preview_display() -> None:
    import tkinter as tk

    from ravan.platform.caret import CaretRect
    from ravan.ui.theme import create_managed_toplevel, destroy_managed_toplevel
    from ravan.ui.waveform_pill import WaveformPillWindow

    try:
        top, owned_root = create_managed_toplevel(None)
    except tk.TclError as exc:
        pytest.skip(f"Tkinter display unavailable: {exc}")

    pill = WaveformPillWindow(parent=top, theme_mode="dark")
    try:
        with patch("ravan.ui.waveform_pill.get_caret_rect", return_value=CaretRect(200, 300, 8, 20)):
            pill.show_recording(language="fa", preview_provider=lambda: "سلام دنیای متن")
            pill.step_frame()
            assert pill._preview_text == "سلام دنیای متن"
            texts = [str(pill._canvas.itemcget(i, "text")) for i in pill._canvas.find_withtag("dyn") if pill._canvas.type(i) == "text"]
            assert any("سلام دنیای متن" in t for t in texts)
            pill.hide()
            assert pill._preview_text == ""
    finally:
        pill.destroy()
        destroy_managed_toplevel(top, owned_root)
