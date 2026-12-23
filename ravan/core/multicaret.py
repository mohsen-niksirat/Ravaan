"""Multi-caret snippet expansion parser supporting `$1`, `$2`, ... and `$0` stops."""

from __future__ import annotations

import re
from dataclasses import dataclass

_TABSTOP_RE = re.compile(r"\$(\d+)")


@dataclass(frozen=True)
class TabStop:
    index: int
    offset: int


@dataclass(frozen=True)
class MultiCaretResult:
    text: str
    stops: tuple[TabStop, ...]


def parse_multicaret(template: str) -> MultiCaretResult:
    """Strip `$N` tabstop markers from `template` and return ordered caret stops.

    Numbered stops (`$1`, `$2`, ...) are ordered ascending; `$0` (final stop)
    is always placed last when present.
    """
    if not template:
        return MultiCaretResult(text="", stops=())

    parts: list[str] = []
    stops: list[TabStop] = []
    pos = 0
    cursor = 0
    for match in _TABSTOP_RE.finditer(template):
        chunk = template[pos : match.start()]
        parts.append(chunk)
        cursor += len(chunk)
        stops.append(TabStop(index=int(match.group(1)), offset=cursor))
        pos = match.end()
    parts.append(template[pos:])

    ordered = sorted(stops, key=lambda s: (s.index == 0, s.index, s.offset))
    return MultiCaretResult(text="".join(parts), stops=tuple(ordered))
