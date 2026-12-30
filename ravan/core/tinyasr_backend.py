"""Thin TinyASR runtime adapter used by VoiceEngine (zero audio disk persistence)."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from ravan.core.model_manager import ModelManager
from ravan.core.tinyasr import (
    TinyASRModel,
    TinyASRSession,
    WordTiming,
    find_tinyasr_dll,
    join_word_timings,
    resolve_tinyasr_lang,
)

log = logging.getLogger(__name__)


def probe_tinyasr(model_manager: ModelManager) -> tuple[str, Path] | None:
    """Return `('tinyasr', dll_path)` when a TinyASR shared library is available."""
    dll = find_tinyasr_dll(model_manager.base_dir)
    if dll is not None:
        return ("tinyasr", dll)
    return None


def resolve_tinyasr_paths(model_manager: ModelManager, model_name: str) -> tuple[Path, Path, str]:
    """Return `(model_path, vad_path, canonical_model_id)` or raise `FileNotFoundError`."""
    preferred = model_name if model_name.startswith("tinyasr-") else "tinyasr-en-fa"
    candidates = [preferred] + [m for m in ("tinyasr-en-fa", "tinyasr-fa") if m != preferred]
    model_id = next((m for m in candidates if model_manager.is_installed(m)), "")
    if not model_id:
        raise FileNotFoundError("Download TinyASR EN/FA or FA model in AI & Voice settings.")
    vad_path = model_manager.silero_vad_path()
    if not vad_path.is_file():
        raise FileNotFoundError("Silero VAD model missing (silero_vad.onnx). Re-download TinyASR model.")
    return model_manager.model_path(model_id), vad_path, model_id


class TinyASRRuntime:
    """Lazy-loading model & streaming session controller for TinyASR."""

    def __init__(self, model_manager: ModelManager) -> None:
        self.model_manager = model_manager
        self._cached: tuple[Path, Path, TinyASRModel] | None = None
        self.session: TinyASRSession | None = None
        self.last_words: list[WordTiming] = []
        self.last_error: str = ""

    def _get_model(self, dll_path: Path, model_name: str) -> tuple[TinyASRModel, str]:
        m_path, v_path, model_id = resolve_tinyasr_paths(self.model_manager, model_name)
        if self._cached is not None and self._cached[0] == dll_path and self._cached[1] == m_path:
            return self._cached[2], model_id
        self.close_model()
        inst = TinyASRModel(dll_path=dll_path, model_path=m_path, vad_path=v_path)
        self._cached = (dll_path, m_path, inst)
        return inst, model_id

    def start_session(self, dll_path: Path, model_name: str, language: str) -> bool:
        self.close_session()
        self.last_error = ""
        try:
            model, model_id = self._get_model(dll_path, model_name)
            lang = resolve_tinyasr_lang(model_id, language, model.languages)
            self.session = model.start_session(lang)
            return True
        except Exception as exc:  # noqa: BLE001
            self.last_error = f"TinyASR start failed: {exc}"
            log.warning("%s", self.last_error)
            return False

    def feed_chunk(self, chunk: bytes) -> bool:
        """Feed PCM16 chunk into active streaming session; return True if end-of-turn fired."""
        if self.session is None or not chunk:
            return False
        try:
            events = self.session.push_pcm16(chunk)
            return any(ev.kind == "eou" and ev.eou_prob > 0.5 for ev in events) and bool(
                self.session.transcript.partial_text
            )
        except Exception as exc:  # noqa: BLE001
            self.last_error = f"TinyASR stream failed: {exc}"
            return False

    @property
    def partial_text(self) -> str:
        return self.session.transcript.partial_text if self.session is not None else ""

    def finish_session(self) -> str:
        if self.session is None:
            return ""
        try:
            text, words = self.session.finish()
            self.last_words = words
            return text
        except Exception as exc:  # noqa: BLE001
            self.last_error = f"TinyASR finish failed: {exc}"
            return ""
        finally:
            self.close_session()

    def transcribe_buffer(
        self, dll_path: Path, model_name: str, language: str, pcm_bytes: bytes
    ) -> tuple[str, list[WordTiming]]:
        self.last_error = ""
        try:
            model, model_id = self._get_model(dll_path, model_name)
            lang = resolve_tinyasr_lang(model_id, language, model.languages)
            words = model.transcribe_pcm16(pcm_bytes, lang)
            self.last_words = words
            return join_word_timings(words), words
        except Exception as exc:  # noqa: BLE001
            self.last_error = f"TinyASR failed: {exc}"
            log.warning("%s", self.last_error)
            return "", []

    def close_session(self) -> None:
        if self.session is not None:
            try:
                self.session.close()
            finally:
                self.session = None

    def close_model(self) -> None:
        self.close_session()
        if self._cached is not None:
            try:
                self._cached[2].close()
            finally:
                self._cached = None


def attach_runtime(engine: Any) -> TinyASRRuntime:
    """Attach or retrieve the `TinyASRRuntime` attached to a `VoiceEngine`."""
    rt = getattr(engine, "_tinyasr_rt", None)
    if rt is None:
        rt = TinyASRRuntime(engine.model_manager)
        engine._tinyasr_rt = rt
    return rt
