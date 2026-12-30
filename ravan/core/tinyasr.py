"""TinyASR v10 (INT4 Zipformer) C-API wrapper, event parser, VAD fetcher, and SRT exporter.

Pure core module: zero `ravan.platform` or `ravan.ui` imports and zero audio disk persistence.
Matches `dkaraush/tinyasr` `include/tinyasr.h` (API version 10, Apache 2.0).
"""

from __future__ import annotations

import array
import ctypes
import gzip
import hashlib
import json
import logging
import os
import shutil
import sys
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ravan.core.network import open_request

log = logging.getLogger(__name__)

TINYASR_API_VERSION = 10
TINYASR_SAMPLE_RATE = 16000
SILERO_VAD_FILENAME = "silero_vad.onnx"
SILERO_VAD_URL = "https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models/silero_vad.onnx.gz"
SILERO_VAD_GZ_SHA256 = "4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13"

_SENTENCE_END_CHARS = (".", "!", "?", "؟", "۔", "…")
_NO_SPACE_BEFORE = (".", ",", ";", ":", "!", "?", "،", "؛", "؟", "۔", "…", ")", "]", "»")
_NO_SPACE_AFTER = ("(", "[", "«")


@dataclass(frozen=True)
class WordTiming:
    """Single recognized word with start/end timestamps in seconds."""

    text: str
    start: float
    end: float
    join: bool = False


@dataclass(frozen=True)
class TinyASREvent:
    """Parsed event from `tinyasr_session_push` or `tinyasr_session_finish`."""

    kind: str  # "commit" | "replace" | "partial" | "eou"
    words: tuple[WordTiming, ...] = ()
    tail: tuple[WordTiming, ...] = ()
    eou_at: float = 0.0
    eou_prob: float = 0.0


@dataclass
class TinyASRTranscript:
    """Accumulated streaming transcript state for a live dictation session."""

    committed: list[WordTiming] = field(default_factory=list)
    partial_open: list[WordTiming] = field(default_factory=list)
    partial_tail: list[WordTiming] = field(default_factory=list)
    last_eou_prob: float = 0.0
    eou_triggered: bool = False

    def apply_events(self, events: list[TinyASREvent]) -> bool:
        """Apply session events in order; return True when an end-of-turn fires."""
        fired = False
        for ev in events:
            if ev.kind == "commit":
                self.committed.extend(ev.words)
            elif ev.kind == "replace":
                self.committed = list(ev.words)
                self.partial_open = []
                self.partial_tail = []
            elif ev.kind == "partial":
                self.partial_open = list(ev.words)
                self.partial_tail = list(ev.tail)
            elif ev.kind == "eou":
                self.last_eou_prob = ev.eou_prob
                if ev.eou_prob > 0.5 and (self.committed or self.partial_open or self.partial_tail):
                    self.eou_triggered = True
                    fired = True
        return fired

    @property
    def committed_text(self) -> str:
        return join_word_timings(self.committed)

    @property
    def partial_text(self) -> str:
        return join_word_timings([*self.committed, *self.partial_open, *self.partial_tail])


def find_tinyasr_dll(models_dir: Path | None = None) -> Path | None:
    """Locate the compiled TinyASR shared library (`RAVAAN_TINYASR_DLL` or models_dir)."""
    env_path = os.environ.get("RAVAAN_TINYASR_DLL", "").strip()
    if env_path:
        candidate = Path(env_path)
        if candidate.is_file():
            return candidate
    if models_dir is None:
        return None
    names = ("tinyasr.dll",) if sys.platform == "win32" else (
        ("libtinyasr.dylib",) if sys.platform == "darwin" else ("libtinyasr.so",)
    )
    for name in names:
        candidate = models_dir / name
        if candidate.is_file():
            return candidate
    return None


def resolve_tinyasr_lang(
    model_id: str,
    requested_lang: str,
    available_langs: tuple[str, ...] = (),
) -> str:
    """Resolve exactly one language code for TinyASR (API v10 forbids lists or empty strings)."""
    req = (requested_lang or "").strip().lower()
    if available_langs:
        by_lower = {code.lower(): code for code in available_langs}
        if req in by_lower:
            return by_lower[req]
        if req == "auto":
            if "fa" in by_lower:
                return by_lower["fa"]
            return available_langs[0]
        return by_lower.get("fa", available_langs[0])
    if req in ("fa", "en"):
        if model_id == "tinyasr-fa" and req == "en":
            return "fa"
        return req
    return "fa"


def pcm16_to_float32_array(pcm_bytes: bytes) -> tuple[Any, int]:
    """Convert signed 16-bit LE PCM bytes to a ctypes float32 array in [-1.0, 1.0]."""
    usable = len(pcm_bytes) - (len(pcm_bytes) % 2)
    if usable <= 0:
        return (ctypes.c_float * 0)(), 0
    samples = array.array("h")
    samples.frombytes(pcm_bytes[:usable])
    if sys.byteorder != "little":
        samples.byteswap()
    count = len(samples)
    buf = (ctypes.c_float * count)()
    inv = 1.0 / 32768.0
    for i, s in enumerate(samples):
        val = s * inv
        buf[i] = -1.0 if val < -1.0 else (1.0 if val > 1.0 else val)
    return buf, count


def _parse_word_obj(item: Any) -> WordTiming | None:
    if not isinstance(item, dict):
        return None
    text = str(item.get("text", ""))
    if not text:
        return None
    start = max(0.0, float(item.get("start", 0.0) or 0.0))
    end = max(start, float(item.get("end", start) or start))
    return WordTiming(text=text, start=start, end=end, join=bool(item.get("join", False)))


def parse_session_events(json_text: str | bytes | None) -> list[TinyASREvent]:
    """Parse JSON event array returned by `tinyasr_session_push` / `tinyasr_session_finish`."""
    if not json_text:
        return []
    raw = json_text.decode("utf-8", errors="replace") if isinstance(json_text, bytes) else json_text
    raw = raw.strip()
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except (ValueError, TypeError):
        log.debug("Ignoring malformed TinyASR session JSON: %.120s", raw)
        return []
    if not isinstance(data, list):
        return []
    events: list[TinyASREvent] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        ev_type = str(item.get("type", "")).lower()
        if ev_type in ("commit", "replace"):
            words = tuple(w for w in (_parse_word_obj(x) for x in item.get("words", [])) if w)
            events.append(TinyASREvent(kind=ev_type, words=words))
        elif ev_type == "partial":
            open_w = tuple(w for w in (_parse_word_obj(x) for x in item.get("open", [])) if w)
            tail_w = tuple(w for w in (_parse_word_obj(x) for x in item.get("tail", [])) if w)
            events.append(TinyASREvent(kind="partial", words=open_w, tail=tail_w))
        elif ev_type == "eou":
            events.append(
                TinyASREvent(
                    kind="eou",
                    eou_at=float(item.get("at", 0.0) or 0.0),
                    eou_prob=float(item.get("p", 0.0) or 0.0),
                )
            )
    return events


def parse_file_words(json_text: str | bytes | None) -> list[WordTiming]:
    """Parse JSON word array returned by `tinyasr_file_next`."""
    if not json_text:
        return []
    raw = json_text.decode("utf-8", errors="replace") if isinstance(json_text, bytes) else json_text
    raw = raw.strip()
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except (ValueError, TypeError):
        return []
    if not isinstance(data, list):
        return []
    return [w for w in (_parse_word_obj(x) for x in data) if w is not None]


def join_word_timings(words: list[WordTiming] | tuple[WordTiming, ...]) -> str:
    """Join word timings cleanly while honoring `join=True`, paragraph breaks, and punctuation."""
    if not words:
        return ""
    parts: list[str] = []
    for w in words:
        tok = w.text
        if not tok:
            continue
        if not parts:
            parts.append(tok)
            continue
        prev = parts[-1]
        if w.join or tok in ("\n", "\n\n") or prev.endswith(("\n", *_NO_SPACE_AFTER)):
            parts.append(tok)
        elif tok[0] in _NO_SPACE_BEFORE:
            parts.append(tok)
        else:
            parts.append(" " + tok)
    return "".join(parts).strip()


def format_srt_timestamp(seconds: float) -> str:
    """Format seconds as SRT timestamp `HH:MM:SS,mmm`."""
    total_ms = max(0, int(round(seconds * 1000.0)))
    ms = total_ms % 1000
    total_s = total_ms // 1000
    sec = total_s % 60
    total_m = total_s // 60
    minute = total_m % 60
    hour = total_m // 60
    return f"{hour:02d}:{minute:02d}:{sec:02d},{ms:03d}"


def format_words_as_srt(
    words: list[WordTiming] | tuple[WordTiming, ...],
    *,
    max_words_per_cue: int = 8,
    max_chars_per_cue: int = 46,
    max_duration_s: float = 5.0,
    pause_break_s: float = 0.85,
    postprocess: Callable[[str], str] | None = None,
) -> str:
    """Group timed words into clean SRT subtitle cues with sentence & pause boundary breaks."""
    clean = [w for w in words if w.text and w.text.strip() and w.text not in ("\n", "\n\n")]
    if not clean:
        return ""

    cues: list[list[WordTiming]] = []
    cur: list[WordTiming] = []
    for word in clean:
        if cur:
            prev = cur[-1]
            gap = word.start - prev.end
            cur_len = len(join_word_timings(cur))
            dur = word.end - cur[0].start
            if (
                prev.text.rstrip().endswith(_SENTENCE_END_CHARS)
                or gap >= pause_break_s
                or len(cur) >= max_words_per_cue
                or cur_len + len(word.text) + 1 > max_chars_per_cue
                or dur > max_duration_s
            ):
                cues.append(cur)
                cur = []
        cur.append(word)
    if cur:
        cues.append(cur)

    blocks: list[str] = []
    for idx, cue in enumerate(cues, start=1):
        raw_line = join_word_timings(cue)
        text = postprocess(raw_line) if postprocess is not None else raw_line
        if not text:
            continue
        start_ts = format_srt_timestamp(cue[0].start)
        end_ts = format_srt_timestamp(max(cue[0].start + 0.1, cue[-1].end))
        blocks.append(f"{idx}\n{start_ts} --> {end_ts}\n{text}")
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def decompress_gz_atomic(gz_path: Path, dest_path: Path) -> Path:
    """Decompress a `.gz` model file atomically to `dest_path`."""
    tmp_path = dest_path.with_suffix(dest_path.suffix + ".tmp")
    try:
        with gzip.open(gz_path, "rb") as src, tmp_path.open("wb") as dst:
            shutil.copyfileobj(src, dst, length=65536)
        shutil.move(str(tmp_path), str(dest_path))
        return dest_path
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def ensure_silero_vad(
    models_dir: Path,
    timeout: float = 30.0,
    verify_checksum: bool = True,
) -> Path:
    """Ensure `silero_vad.onnx` exists in `models_dir`, downloading via centralized network guard."""
    target = models_dir / SILERO_VAD_FILENAME
    if target.is_file() and target.stat().st_size > 0:
        return target
    models_dir.mkdir(parents=True, exist_ok=True)
    gz_part = models_dir / f"{SILERO_VAD_FILENAME}.gz.part"
    try:
        req = urllib.request.Request(
            SILERO_VAD_URL, headers={"User-Agent": "Ravaan-Voice/4.4"}, method="GET"
        )
        digest = hashlib.sha256()
        with open_request(req, timeout=timeout) as resp, gz_part.open("wb") as out_fh:
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                out_fh.write(chunk)
                digest.update(chunk)
        if verify_checksum and digest.hexdigest().lower() != SILERO_VAD_GZ_SHA256:
            raise ValueError("SHA-256 verification failed for silero_vad.onnx.gz")
        return decompress_gz_atomic(gz_part, target)
    finally:
        gz_part.unlink(missing_ok=True)


def _bind_c_api(lib: ctypes.CDLL) -> None:
    """Declare exact C prototypes matching `include/tinyasr.h` (API version 10)."""
    vp, cp, fp = ctypes.c_void_p, ctypes.c_char_p, ctypes.POINTER(ctypes.c_float)
    lib.tinyasr_version.restype = ctypes.c_uint32
    lib.tinyasr_load_file.argtypes = [cp, cp, cp, ctypes.c_size_t]
    lib.tinyasr_load_file.restype = vp
    lib.tinyasr_free.argtypes = [vp]
    lib.tinyasr_free.restype = None
    lib.tinyasr_chunk_ms.argtypes = [vp]
    lib.tinyasr_chunk_ms.restype = ctypes.c_uint32
    lib.tinyasr_lang_count.argtypes = [vp]
    lib.tinyasr_lang_count.restype = ctypes.c_uint32
    lib.tinyasr_lang.argtypes = [vp, ctypes.c_uint32]
    lib.tinyasr_lang.restype = cp
    lib.tinyasr_set_threads.argtypes = [vp, ctypes.c_uint32]
    lib.tinyasr_set_threads.restype = None
    lib.tinyasr_session_new.argtypes = [vp, cp, vp, ctypes.c_uint32, ctypes.c_int, cp, ctypes.c_size_t]
    lib.tinyasr_session_new.restype = vp
    lib.tinyasr_session_push.argtypes = [vp, fp, ctypes.c_size_t]
    lib.tinyasr_session_push.restype = cp
    lib.tinyasr_session_finish.argtypes = [vp]
    lib.tinyasr_session_finish.restype = cp
    lib.tinyasr_session_free.argtypes = [vp]
    lib.tinyasr_session_free.restype = None
    lib.tinyasr_file_new.argtypes = [vp, cp, ctypes.c_uint32, cp, ctypes.c_size_t]
    lib.tinyasr_file_new.restype = vp
    lib.tinyasr_file_push.argtypes = [vp, fp, ctypes.c_size_t]
    lib.tinyasr_file_push.restype = None
    lib.tinyasr_file_finish.argtypes = [vp]
    lib.tinyasr_file_finish.restype = None
    lib.tinyasr_file_next.argtypes = [vp]
    lib.tinyasr_file_next.restype = cp
    lib.tinyasr_file_free.argtypes = [vp]
    lib.tinyasr_file_free.restype = None


class TinyASRSession:
    """Active streaming recognition session wrapping `tinyasr_session*`."""

    def __init__(self, lib: Any, handle: Any, lang: str) -> None:
        self._lib = lib
        self._handle = handle
        self.lang = lang
        self.transcript = TinyASRTranscript()

    def push_pcm16(self, pcm_bytes: bytes) -> list[TinyASREvent]:
        if not self._handle or not pcm_bytes:
            return []
        buf, count = pcm16_to_float32_array(pcm_bytes)
        if count <= 0:
            return []
        raw = self._lib.tinyasr_session_push(self._handle, buf, count)
        events = parse_session_events(raw)
        self.transcript.apply_events(events)
        return events

    def finish(self) -> tuple[str, list[WordTiming]]:
        if not self._handle:
            return self.transcript.committed_text, list(self.transcript.committed)
        raw = self._lib.tinyasr_session_finish(self._handle)
        events = parse_session_events(raw)
        self.transcript.apply_events(events)
        return self.transcript.committed_text, list(self.transcript.committed)

    def close(self) -> None:
        if self._handle:
            self._lib.tinyasr_session_free(self._handle)
            self._handle = None


class TinyASRModel:
    """Loaded TinyASR model instance owning `tinyasr_models*`."""

    def __init__(self, dll_path: Path, model_path: Path, vad_path: Path, *, threads: int = 2) -> None:
        self._lib = ctypes.CDLL(str(dll_path))
        _bind_c_api(self._lib)
        api_ver = int(self._lib.tinyasr_version())
        if api_ver != TINYASR_API_VERSION:
            raise RuntimeError(f"Unsupported TinyASR C-API version {api_ver} (expected {TINYASR_API_VERSION})")
        err_buf = ctypes.create_string_buffer(512)
        handle = self._lib.tinyasr_load_file(
            str(model_path).encode("utf-8"),
            str(vad_path).encode("utf-8"),
            err_buf,
            len(err_buf),
        )
        if not handle:
            reason = err_buf.value.decode("utf-8", errors="replace").strip() or "unknown load error"
            raise RuntimeError(f"Failed to load TinyASR model: {reason}")
        self._handle = handle
        if threads > 1:
            self._lib.tinyasr_set_threads(self._handle, int(threads))
        n_langs = int(self._lib.tinyasr_lang_count(self._handle))
        self.languages: tuple[str, ...] = tuple(
            (self._lib.tinyasr_lang(self._handle, i) or b"").decode("utf-8", errors="replace")
            for i in range(n_langs)
        )

    def start_session(self, lang: str, *, beam: int = 4, low_cpu: bool = False) -> TinyASRSession:
        err_buf = ctypes.create_string_buffer(512)
        handle = self._lib.tinyasr_session_new(
            self._handle, lang.encode("utf-8"), None, int(beam), int(bool(low_cpu)), err_buf, len(err_buf)
        )
        if not handle:
            reason = err_buf.value.decode("utf-8", errors="replace").strip() or "session_new failed"
            raise RuntimeError(f"TinyASR session error: {reason}")
        return TinyASRSession(self._lib, handle, lang)

    def transcribe_pcm16(self, pcm_bytes: bytes, lang: str, *, beam: int = 4) -> list[WordTiming]:
        err_buf = ctypes.create_string_buffer(512)
        f_handle = self._lib.tinyasr_file_new(
            self._handle, lang.encode("utf-8"), int(beam), err_buf, len(err_buf)
        )
        if not f_handle:
            reason = err_buf.value.decode("utf-8", errors="replace").strip() or "file_new failed"
            raise RuntimeError(f"TinyASR file error: {reason}")
        words: list[WordTiming] = []
        try:
            buf, count = pcm16_to_float32_array(pcm_bytes)
            if count > 0:
                self._lib.tinyasr_file_push(f_handle, buf, count)
            self._lib.tinyasr_file_finish(f_handle)
            while True:
                raw = self._lib.tinyasr_file_next(f_handle)
                if not raw:
                    break
                words.extend(parse_file_words(raw))
        finally:
            self._lib.tinyasr_file_free(f_handle)
        return words

    def close(self) -> None:
        if self._handle:
            self._lib.tinyasr_free(self._handle)
            self._handle = None
