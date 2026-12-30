"""Local transcription of recorded WAV files (strictly offline, no cloud fallback)."""

from __future__ import annotations

import wave
from dataclasses import dataclass
from pathlib import Path

from .tinyasr import WordTiming, format_words_as_srt
from .voice import VoiceEngine, postprocess_dictation


@dataclass(frozen=True)
class LocalTranscriptionResult:
    ok: bool
    raw_text: str = ""
    text: str = ""
    error: str = ""
    backend: str = ""
    words: tuple[WordTiming, ...] = ()
    srt: str = ""


def _read_pcm16_wav(wav_path: Path) -> tuple[bytes, str]:
    if not wav_path.is_file():
        return b"", f"Audio file not found: {wav_path}"
    try:
        with wave.open(str(wav_path), "rb") as audio:
            if (audio.getframerate(), audio.getnchannels(), audio.getsampwidth()) != (16000, 1, 2):
                return b"", "Expected 16 kHz mono PCM16 WAV"
            if audio.getnframes() > 600 * 16000:
                return b"", "Recording exceeds ten minutes"
            return audio.readframes(audio.getnframes()), ""
    except (wave.Error, OSError) as exc:
        return b"", f"Invalid WAV file: {exc}"


def transcribe_local_file_detailed(path: str, model: str, language: str) -> LocalTranscriptionResult:
    """Transcribe a 16 kHz mono PCM16 WAV file strictly offline with optional word timings/SRT."""
    data, err = _read_pcm16_wav(Path(path))
    if err:
        return LocalTranscriptionResult(ok=False, error=err)

    engine = VoiceEngine(model_name=model, language=language, mode="offline")
    raw = engine._run_local_asr(data)
    if not raw:
        return LocalTranscriptionResult(
            ok=False,
            error=engine.last_error or "No local ASR output (check local model and backend).",
            backend=engine.backend_name,
        )
    words = tuple(engine.last_words)
    srt_text = format_words_as_srt(words, postprocess=postprocess_dictation) if words else ""
    return LocalTranscriptionResult(
        ok=True,
        raw_text=raw,
        text=postprocess_dictation(raw),
        backend=engine.backend_name,
        words=words,
        srt=srt_text,
    )


def transcribe_local_file(path: str, model: str, language: str) -> str:
    """Read a bounded PCM recording using only the local dictation backend."""
    res = transcribe_local_file_detailed(path, model, language)
    if not res.ok:
        if "Expected 16 kHz" in res.error or "exceeds ten minutes" in res.error:
            raise ValueError(res.error)
        return ""
    return res.text


def export_local_audio_srt(
    audio_path: str,
    model: str,
    language: str,
    output_srt_path: str | None = None,
) -> LocalTranscriptionResult:
    """Transcribe a local WAV offline and generate (and optionally save) timestamped SRT."""
    res = transcribe_local_file_detailed(audio_path, model, language)
    if not res.ok:
        return res
    if not res.srt:
        return LocalTranscriptionResult(
            ok=False,
            raw_text=res.raw_text,
            text=res.text,
            backend=res.backend,
            error="Word timestamps require TinyASR (tinyasr.dll + tinyasr-en-fa/fa model).",
        )
    if output_srt_path:
        Path(output_srt_path).write_text(res.srt, encoding="utf-8")
    return res
