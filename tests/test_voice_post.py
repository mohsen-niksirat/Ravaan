"""Unit tests for offline voice post-processing and Whisper model recommendation."""

from __future__ import annotations

from ravan.core.voice_post import postprocess_transcript, recommend_whisper_model


def test_postprocess_transcript():
    assert postprocess_transcript("") == ""
    out = postprocess_transcript("در رابطه با ارسال فایل ممنون میشم")
    assert "دربارهٔ" in out
    assert "سپاسگزار خواهم بود" in out


def test_recommend_whisper_model():
    assert recommend_whisper_model(2.0) == "tiny"
    assert recommend_whisper_model(4.0) == "base"
    assert recommend_whisper_model(16.0) == "small"
