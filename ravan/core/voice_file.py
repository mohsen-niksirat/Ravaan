"""Local transcription of recorded WAV files."""

import wave

from .voice import VoiceEngine, postprocess_dictation


def transcribe_local_file(path: str, model: str, language: str) -> str:
    """Read a bounded PCM recording using only the local dictation backend."""
    with wave.open(path, "rb") as audio:
        if (audio.getframerate(), audio.getnchannels(), audio.getsampwidth()) != (16000, 1, 2):
            raise ValueError("Expected 16 kHz mono PCM16")
        if audio.getnframes() > 600 * 16000:
            raise ValueError("Recording exceeds ten minutes")
        data = audio.readframes(audio.getnframes())
    engine = VoiceEngine(model_name=model, language=language, mode="offline")
    return postprocess_dictation(engine._run_local_asr(data))
