"""Offline voice transcription post-processing and Whisper model sizing helper."""

from __future__ import annotations

from .grammar_fa import apply_grammar_suggestions
from .normalizer import normalize_persian


def postprocess_transcript(text: str, *, apply_grammar: bool = True) -> str:
    """Normalize Persian ZWNJ/punctuation and optionally apply grammar rules to dictation output."""
    if not text or not text.strip():
        return ""
    cleaned = normalize_persian(text.strip(), fix_grammar=True)
    if apply_grammar:
        cleaned = apply_grammar_suggestions(cleaned)
    return cleaned


def recommend_whisper_model(ram_gb: float) -> str:
    """Recommend a local whisper.cpp model size based on available system RAM (GB)."""
    if ram_gb < 4.0:
        return "tiny"
    if ram_gb < 8.0:
        return "base"
    return "small"


def recommend_voice_model(ram_gb: float, *, tinyasr_available: bool = False) -> str:
    """Recommend the best offline voice model, preferring TinyASR EN/FA when available."""
    if tinyasr_available:
        return "tinyasr-en-fa"
    return f"whisper-{recommend_whisper_model(ram_gb)}"
