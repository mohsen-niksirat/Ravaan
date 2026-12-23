"""Local transcription of recorded WAV files (strictly offline, no cloud fallback)."""

from __future__ import annotations

import wave
from dataclasses import dataclass
from pathlib import Path

from .voice import VoiceEngine, postprocess_dictation


@dataclass(frozen=True)
class LocalTranscriptionResult:
    ok: bool
    raw_text: str = ""
    text: str = ""
    error: str = ""
    backend: str = ""


def transcribe_local_file_detailed(path: str, model: str, language: str) -> LocalTranscriptionResult:
    """Transcribe a 16 kHz mono PCM16 WAV file strictly offline with clear diagnostics."""
    wav_path = Path(path)
    if not wav_path.is_file():
        return LocalTranscriptionResult(ok=False, error=f"Audio file not found: {path}")
    try:
        with wave.open(str(wav_path), "rb") as audio:
            if (audio.getframerate(), audio.getnchannels(), audio.getsampwidth()) != (16000, 1, 2):
                return LocalTranscriptionResult(ok=False, error="Expected 16 kHz mono PCM16 WAV")
            if audio.getnframes() > 600 * 16000:
                return LocalTranscriptionResult(ok=False, error="Recording exceeds ten minutes")
            data = audio.readframes(audio.getnframes())
    except (wave.Error, OSError) as exc:
        return LocalTranscriptionResult(ok=False, error=f"Invalid WAV file: {exc}")

    engine = VoiceEngine(model_name=model, language=language, mode="offline")
    raw = engine._run_local_asr(data)
    if not raw:
        return LocalTranscriptionResult(
            ok=False,
            error=engine.last_error or "No local ASR output (check local model and backend).",
        )
    return LocalTranscriptionResult(ok=True, raw_text=raw, text=postprocess_dictation(raw))


def transcribe_local_file(path: str, model: str, language: str) -> str:
    """Read a bounded PCM recording using only the local dictation backend."""
    res = transcribe_local_file_detailed(path, model, language)
    if not res.ok:
        if "Expected 16 kHz" in res.error or "exceeds ten minutes" in res.error:
            raise ValueError(res.error)
        return ""
    return res.text
