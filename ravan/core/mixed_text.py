"""Conservative conversion of mixed prose; leave code, links and names intact."""

from __future__ import annotations

import re
from functools import lru_cache

from .autofix import AutoFixEngine
from .dict import Dictionary
from .translit import TranslitEngine

_PROTECTED = re.compile(r"(```[\s\S]*?```|`[^`\n]*`|\s+)")
_WORD = re.compile(r"([«(“]*)([a-zA-Zآ-ی‌]+)([»)”.,!؟،؛?]*)")


def protected_name(word: str) -> bool:
    return word.isascii() and (word.isupper() or any(ch.isupper() for ch in word[1:]))


@lru_cache(maxsize=1)
def _engines():
    english, persian = Dictionary.english(), Dictionary.persian()
    return AutoFixEngine(en_dict=english, fa_dict=persian), TranslitEngine(dict_persian=persian)


def convert_mixed(text: str, finglish: bool = False) -> str:
    layout, translit = _engines()
    original = _PROTECTED.split(text)
    parts = original.copy()
    def strong_signal(token: str) -> bool:
        match = _WORD.fullmatch(token)
        if not match:
            return False
        word = match[2].lower()
        return word in translit.mappings and not layout.is_en_word(word)

    for i, token in enumerate(parts):
        match = _WORD.fullmatch(token)
        if not match:
            continue
        before, word, after = match.groups()
        if protected_name(word):
            continue
        if finglish:
            if not word.isascii() or word.lower() not in translit.mappings:
                continue
            neighbors = original[max(0, i - 4):i + 5]
            if layout.is_en_word(word) and word.lower() != "salam" and not any(map(strong_signal, neighbors)):
                continue
            replacement = translit.top_candidate(word)
        else:
            detected = layout.detect(word, active_layout="en" if word.isascii() else "fa")
            replacement = detected[0] if detected else None
        if replacement:
            parts[i] = before + replacement + after
    return "".join(parts)
