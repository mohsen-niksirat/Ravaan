"""Offline + Hybrid Voice Dictation engine (zero audio disk persistence)."""

from __future__ import annotations

import io
import json
import logging
import os
import subprocess
import threading
import time
import urllib.error
import urllib.request
import uuid
import wave
from collections import deque
from collections.abc import Callable
from enum import Enum, auto
from pathlib import Path
from typing import Any

from ravan.core.crypto import decrypt_secret
from ravan.core.model_manager import ModelManager
from ravan.core.network import open_request
from ravan.core.normalizer import normalize_persian
from ravan.core.transform import normalize_text

log = logging.getLogger(__name__)


class VoiceState(Enum):
    IDLE = auto()
    RECORDING = auto()
    TRANSCRIBING = auto()


def pcm16_to_wav_bytes(pcm_bytes: bytes, sample_rate: int = 16000, channels: int = 1) -> bytes:
    """Wrap raw 16-bit signed LE PCM bytes into an in-memory RIFF/WAV container."""
    if not pcm_bytes:
        return b""
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_bytes)
    return buf.getvalue()


def compute_pcm16_level(pcm_bytes: bytes) -> float:
    """Cross-platform normalized RMS calculation for 16-bit signed LE PCM bytes."""
    import array
    import math
    import sys

    if len(pcm_bytes) < 2:
        return 0.0
    usable = len(pcm_bytes) - (len(pcm_bytes) % 2)
    samples = array.array("h")
    samples.frombytes(pcm_bytes[:usable])
    if sys.byteorder != "little":
        samples.byteswap()
    n = len(samples)
    if n == 0:
        return 0.0
    raw = math.sqrt(sum(s * s for s in samples) / n) / 32768.0
    return 0.0 if raw <= 0.0 else max(0.0, min(1.0, math.pow(raw, 0.55) * 1.35))


def postprocess_dictation(text: str, digit_mode: str = "keep") -> str:
    """Clean recognized speech with Persian normalization, ZWNJ cohesion, and grammar rules."""
    cleaned = (text or "").strip()
    if not cleaned:
        return ""
    mode = digit_mode if digit_mode in ("auto", "fa", "en", "keep") else "keep"
    result = normalize_persian(cleaned, digits=mode, fix_zwnj=True, fix_spacing=True, fix_punctuation=True, fix_grammar=True)  # type: ignore[arg-type]
    return normalize_text(result).strip()


def _build_multipart_audio_payload(wav_bytes: bytes, model: str, language: str) -> tuple[bytes, str]:
    """Build multipart/form-data payload in memory for OpenAI/Groq Whisper transcription."""
    boundary = f"----RavaanVoiceBoundary{uuid.uuid4().hex}"
    parts: list[bytes] = []

    def _add_field(name: str, value: str) -> None:
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())

    _add_field("model", model or "whisper-1")
    if language and language != "auto":
        _add_field("language", language)
    _add_field("response_format", "json")
    parts.append(
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="dictation.wav"\r\n'
        f"Content-Type: audio/wav\r\n\r\n".encode()
    )
    parts.extend((wav_bytes, f"\r\n--{boundary}--\r\n".encode()))
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


class VoiceEngine:
    """Offline + hybrid ASR controller with strict zero-audio-disk-persistence policy."""

    def __init__(
        self,
        model_name: str = "base",
        language: str = "fa",
        mode: str = "offline",
        cloud_endpoint: str = "https://api.openai.com/v1",
        cloud_model: str = "whisper-1",
        api_key_encrypted: str = "",
        digit_mode: str = "keep",
        model_manager: ModelManager | None = None,
        auto_stop_on_eou: bool = False,
        streaming_preview: bool = True,
        on_eou_callback: Callable[[], None] | None = None,
    ) -> None:
        self.model_name, self.language = model_name, language
        self.mode = mode if mode in ("offline", "cloud", "hybrid") else "offline"
        self.cloud_endpoint = (cloud_endpoint or "https://api.openai.com/v1").rstrip("/")
        self.cloud_model, self.api_key_encrypted = cloud_model or "whisper-1", api_key_encrypted
        self.digit_mode, self.model_manager = digit_mode, model_manager or ModelManager()
        self.auto_stop_on_eou, self.streaming_preview = bool(auto_stop_on_eou), bool(streaming_preview)
        self.on_eou_callback = on_eou_callback
        self.state, self._audio_buffer, self._lock = VoiceState.IDLE, io.BytesIO(), threading.Lock()
        self._start_time, self._latest_rms, self._last_error = 0.0, 0.0, ""
        self._rms_history: deque[float] = deque([0.0] * 18, maxlen=18)
        self._backend: Any = None
        self._loaded_fw_model: tuple[str, Any] | None = None
        self._tinyasr_rt: Any = None
        self._eou_fired = False
        self._last_words: list[Any] = []
        self._probe_backend()

    def _probe_backend(self) -> None:
        """Probe available local offline ASR engines or Cloud API fallback."""
        from ravan.core.tinyasr_backend import probe_tinyasr

        prefer_tinyasr = self.model_name.startswith("tinyasr-")
        cli_env = os.environ.get("RAVAAN_WHISPER_CLI", "").strip()
        cli = Path(cli_env or self.model_manager.base_dir / "whisper-cli.exe")
        if prefer_tinyasr:
            ta = probe_tinyasr(self.model_manager)
            if ta is not None:
                self._backend = ta
                return
        if cli.is_absolute() and cli.is_file() and (cli_env or not prefer_tinyasr):
            self._backend = ("whisper.cpp", cli)
            return
        ta = probe_tinyasr(self.model_manager)
        if ta is not None and not cli_env:
            self._backend = ta
            return
        for name in ("faster_whisper", "whisper", "vosk"):
            try:
                self._backend = (name, __import__(name))
                return
            except ImportError:
                pass
        if self.mode in ("cloud", "hybrid") and self._resolve_api_key():
            self._backend = ("cloud_whisper", None)
            return
        self._backend = ("unavailable", None)

    @property
    def backend_name(self) -> str:
        return self._backend[0] if self._backend else "none"

    @property
    def latest_rms(self) -> float:
        return self._latest_rms

    @property
    def rms_history(self) -> list[float]:
        return list(self._rms_history)

    @property
    def last_error(self) -> str:
        return self._last_error

    @property
    def last_words(self) -> list[Any]:
        return list(self._last_words)

    @property
    def partial_transcript(self) -> str:
        rt = self._tinyasr_rt
        return rt.partial_text if (rt is not None and self.streaming_preview) else ""

    @property
    def elapsed_seconds(self) -> float:
        if self.state == VoiceState.IDLE or self._start_time <= 0.0:
            return 0.0
        return max(0.0, time.monotonic() - self._start_time)

    def _resolve_api_key(self) -> str:
        if not self.api_key_encrypted:
            return ""
        try:
            return decrypt_secret(self.api_key_encrypted).strip()
        except Exception:  # noqa: BLE001
            return self.api_key_encrypted.strip()

    def start_recording(self) -> bool:
        """Start recording audio into in-memory buffer."""
        with self._lock:
            if self.state != VoiceState.IDLE:
                return False
            self.state = VoiceState.RECORDING
            self._audio_buffer = io.BytesIO()
            self._start_time = time.monotonic()
            self._latest_rms = 0.0
            self._last_error = ""
            self._rms_history = deque([0.0] * 18, maxlen=18)
            self._eou_fired = False
            self._last_words = []
            if self.mode != "cloud" and self.backend_name == "tinyasr" and (self.streaming_preview or self.auto_stop_on_eou):
                from ravan.core.tinyasr_backend import attach_runtime

                attach_runtime(self).start_session(self._backend[1], self.model_name, self.language)
            log.info("Voice recording started (in-memory buffer, mode=%s)", self.mode)
            return True

    def record_chunk(self, chunk: bytes, rms: float | None = None) -> None:
        """Append raw audio PCM bytes to in-memory buffer and update real-time level."""
        notify_eou = False
        with self._lock:
            if self.state == VoiceState.RECORDING and chunk:
                self._audio_buffer.write(chunk)
                level = float(rms) if rms is not None else compute_pcm16_level(chunk)
                self._latest_rms = max(0.0, min(1.0, level))
                self._rms_history.append(self._latest_rms)
                if self._tinyasr_rt is not None and self._tinyasr_rt.session is not None:
                    eou = self._tinyasr_rt.feed_chunk(chunk)
                    if eou and self.auto_stop_on_eou and not self._eou_fired:
                        self._eou_fired = True
                        notify_eou = True
        if notify_eou and callable(self.on_eou_callback):
            self.on_eou_callback()

    def stop_recording_and_transcribe(self, mock_result: str | None = None) -> str:
        """Stop recording, transcribe in-memory audio, normalize Persian, and wipe RAM buffer."""
        with self._lock:
            if self.state != VoiceState.RECORDING:
                return ""
            self.state = VoiceState.TRANSCRIBING
            raw_audio = self._audio_buffer.getvalue()
            self._audio_buffer.close()
            self._audio_buffer = io.BytesIO()
            self._latest_rms = 0.0

        try:
            if mock_result is not None:
                recognized = mock_result
            elif self._tinyasr_rt is not None and self._tinyasr_rt.session is not None and self.mode != "cloud":
                recognized = self._tinyasr_rt.finish_session()
                self._last_words = list(self._tinyasr_rt.last_words)
                if not recognized:
                    self._last_error = self._tinyasr_rt.last_error
                    if self.mode == "hybrid" and self._resolve_api_key():
                        recognized = self._run_cloud_asr(raw_audio)
            else:
                recognized = self._run_inference(raw_audio)

            if not recognized:
                return ""

            normalized = postprocess_dictation(recognized, digit_mode=self.digit_mode)
            log.info("Voice dictation transcribed (%d chars)", len(normalized))
            return normalized
        finally:
            raw_audio = b""
            with self._lock:
                self.state = VoiceState.IDLE

    def _run_local_asr(self, pcm_bytes: bytes) -> str:
        """Run local ASR strictly in-memory without writing temp .wav files."""
        backend, mod = self._backend
        wav_bytes = pcm16_to_wav_bytes(pcm_bytes) if not pcm_bytes.startswith(b"RIFF") else pcm_bytes
        lang_arg = None if self.language == "auto" else self.language
        size_hint = self.model_name.replace("whisper-", "")

        if backend == "tinyasr":
            from ravan.core.tinyasr_backend import attach_runtime

            rt = attach_runtime(self)
            text, self._last_words = rt.transcribe_buffer(mod, self.model_name, self.language, pcm_bytes)
            self._last_error = "" if text else rt.last_error
            return text

        if backend == "whisper.cpp":
            if not self.model_manager.is_installed(self.model_name):
                self._last_error = "Download the selected Whisper model in AI & Voice."
                return ""
            try:
                proc = subprocess.run(
                    [str(mod), "-m", str(self.model_manager.model_path(self.model_name)), "-l", lang_arg or "auto", "-nt", "-np", "-f", "-"],
                    input=wav_bytes, capture_output=True, timeout=120, check=True,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                return proc.stdout.decode("utf-8-sig", errors="replace").strip()
            except (OSError, subprocess.SubprocessError) as exc:
                self._last_error = f"whisper.cpp failed: {exc}"
                return ""

        if backend == "unavailable":
            self._last_error = "Install TinyASR (tinyasr.dll + EN/FA model) or set RAVAAN_WHISPER_CLI."
            return ""

        if backend == "faster_whisper" and mod is not None:
            try:
                if self._loaded_fw_model is None or self._loaded_fw_model[0] != size_hint:
                    self._loaded_fw_model = (size_hint, mod.WhisperModel(size_hint, device="cpu", compute_type="int8", local_files_only=True))
                segments, _ = self._loaded_fw_model[1].transcribe(io.BytesIO(wav_bytes), language=lang_arg)
                return " ".join(seg.text for seg in segments).strip()
            except Exception as exc:  # noqa: BLE001
                self._last_error = f"faster-whisper failed: {exc}"
                return ""

        if backend == "whisper" and mod is not None:
            try:
                import numpy as np  # type: ignore

                checkpoint = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "whisper" / f"{size_hint}.pt"
                if not checkpoint.is_file():
                    self._last_error = "Local Whisper checkpoint missing."
                    return ""
                samples = np.frombuffer(pcm_bytes, dtype=np.int16).astype(np.float32) / 32768.0
                return str(mod.load_model(str(checkpoint)).transcribe(samples, language=lang_arg).get("text", "")).strip()
            except Exception as exc:  # noqa: BLE001
                self._last_error = f"whisper failed: {exc}"
                return ""

        if backend == "vosk" and mod is not None:
            try:
                model_dir = self.model_manager.base_dir / "vosk-fa"
                if not model_dir.is_dir():
                    return ""
                rec = mod.KaldiRecognizer(mod.Model(str(model_dir)), 16000)
                rec.AcceptWaveform(pcm_bytes)
                return str(json.loads(rec.FinalResult()).get("text", "")).strip()
            except Exception as exc:  # noqa: BLE001
                self._last_error = f"vosk failed: {exc}"
                return ""

        return ""

    def _run_cloud_asr(self, pcm_bytes: bytes, timeout: float = 30.0) -> str:
        """Send in-memory WAV audio to OpenAI/Groq compatible /audio/transcriptions."""
        api_key = self._resolve_api_key()
        if not api_key:
            self._last_error = "Cloud Whisper API key is missing"
            return ""
        wav_bytes = pcm16_to_wav_bytes(pcm_bytes) if not pcm_bytes.startswith(b"RIFF") else pcm_bytes
        body, content_type = _build_multipart_audio_payload(wav_bytes=wav_bytes, model=self.cloud_model, language=self.language)
        req = urllib.request.Request(
            f"{self.cloud_endpoint}/audio/transcriptions", data=body,
            headers={"Content-Type": content_type, "Authorization": f"Bearer {api_key}"}, method="POST",
        )
        try:
            with open_request(req, timeout=timeout) as resp:
                return str(json.loads(resp.read().decode("utf-8")).get("text", "")).strip()
        except urllib.error.HTTPError as exc:
            self._last_error = f"Cloud ASR HTTP {exc.code}"
        except urllib.error.URLError as exc:
            self._last_error = f"Cloud ASR unavailable: {exc.reason}"
        return ""

    def _run_inference(self, audio_bytes: bytes) -> str:
        """Dispatch offline, cloud, or hybrid inference against RAM audio bytes."""
        if not audio_bytes:
            return ""
        if self.mode == "cloud":
            return self._run_cloud_asr(audio_bytes)
        text = self._run_local_asr(audio_bytes)
        if text:
            return text
        if self.mode == "hybrid" and self._resolve_api_key():
            return self._run_cloud_asr(audio_bytes)
        return ""

    def cancel(self) -> None:
        """Cancel recording and immediately discard RAM audio buffer."""
        with self._lock:
            self._audio_buffer.close()
            self._audio_buffer = io.BytesIO()
            self.state = VoiceState.IDLE
            self._latest_rms = 0.0
            self._eou_fired = False
            self._rms_history = deque([0.0] * 18, maxlen=18)
            if self._tinyasr_rt is not None:
                self._tinyasr_rt.close_session()
            log.info("Voice recording cancelled and buffer discarded")
