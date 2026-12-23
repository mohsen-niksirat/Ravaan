"""Tests for Phase 3 (offline WAV diagnostics) and Phase 4 (Hub index consistency)."""

from __future__ import annotations

import json
import wave
from pathlib import Path
from unittest.mock import patch

from ravan.core.hub import BUILTIN_HUB_PACKS, _pack_from_dict
from ravan.core.voice_file import transcribe_local_file_detailed

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_hub_index_matches_builtin_packs_and_parses():
    raw = json.loads((REPO_ROOT / "hub" / "index.json").read_text(encoding="utf-8"))
    parsed = [_pack_from_dict(item) for item in raw["packs"]]
    assert all(p is not None for p in parsed)
    assert {p.pack_id for p in parsed if p} == {p.pack_id for p in BUILTIN_HUB_PACKS}
    for pack in parsed:
        assert pack is not None
        assert pack.download_url.startswith("builtin://")
        assert len(pack.builtin_snippets) == pack.snippet_count


def test_voice_file_missing_and_bad_format_and_missing_model(tmp_path):
    missing = transcribe_local_file_detailed(str(tmp_path / "nope.wav"), "whisper-tiny", "fa")
    assert not missing.ok and "not found" in missing.error.lower()

    bad_wav = tmp_path / "bad.wav"
    with wave.open(str(bad_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(44100)
        wf.writeframes(b"\x00" * 16)
    bad = transcribe_local_file_detailed(str(bad_wav), "whisper-tiny", "fa")
    assert not bad.ok and "16 khz" in bad.error.lower()

    good_wav = tmp_path / "good.wav"
    with wave.open(str(good_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(b"\x00" * 3200)
    with patch("ravan.core.voice.VoiceEngine._run_local_asr", return_value=""):
        res = transcribe_local_file_detailed(str(good_wav), "whisper-tiny", "fa")
        assert not res.ok and res.error
