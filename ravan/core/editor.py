"""Explicit, preview-only Persian editing operations."""

from __future__ import annotations

import re
from typing import Literal

from .normalizer import normalize_persian
from .thesaurus import lookup_harakat_variants, lookup_synonyms

OutputKind = Literal["transform", "report", "lexicon"]

TOOL_OUTPUT_KINDS: dict[str, OutputKind] = {
    "review": "report",
    "grammar_review": "report",
    "lexicon": "lexicon",
}


def edit_output_kind(mode: str) -> OutputKind:
    """Return the output kind for an editor tool mode."""
    return TOOL_OUTPUT_KINDS.get(mode, "transform")


def can_chain_output(mode: str) -> bool:
    """Return True only when a tool produces transformed text safe to replace source."""
    return edit_output_kind(mode) == "transform"

_FORMAL = {
    "میشه": "می‌شود", "می‌شه": "می‌شود", "میخوام": "می‌خواهم", "می‌خوام": "می‌خواهم",
    "میتونم": "می‌توانم", "می‌تونم": "می‌توانم", "میکنم": "می‌کنم",
    "راجب": "دربارهٔ", "گزارشتون": "گزارش شما", "ممنونم": "سپاسگزارم",
}
_TOKEN = re.compile(r"[آ-ی‌]+")
_REPEAT = re.compile(r"(?<![\w‌])([آ-ی‌]{2,})(?:[ \t]+\1)+(?![\w‌])")


def edit_text(text: str, mode: str) -> str:
    if mode.startswith("paste:"):
        from .advanced_paste import transform_clipboard_content

        return transform_clipboard_content(text, mode.removeprefix("paste:"))
    if mode == "unique":
        return "\n".join(dict.fromkeys(line for line in text.splitlines() if line.strip()))
    if mode == "sort":
        return "\n".join(sorted(text.splitlines(), key=str.casefold))
    if mode in ("layout", "finglish"):
        from .mixed_text import convert_mixed

        return convert_mixed(text, finglish=mode == "finglish")
    if mode == "lexicon":
        word = text.strip()
        return "\n".join(dict.fromkeys(lookup_synonyms(word) + lookup_harakat_variants(word)))
    if mode == "repeat":
        return _REPEAT.sub(r"\1", text)
    if mode == "formal":
        return _TOKEN.sub(lambda match: _FORMAL.get(match[0], match[0]), text)
    if mode == "grammar_fa":
        from .grammar_fa import apply_grammar_suggestions

        return apply_grammar_suggestions(text)
    if mode == "grammar_review":
        from .grammar_fa import format_grammar_review

        return format_grammar_review(text)
    if mode == "review":
        notes = [f"تکرار واژه در جایگاه {m.start() + 1} — {m[1]}" for m in _REPEAT.finditer(text)]
        pairs = {"(": ")", "[": "]", "{": "}", "«": "»"}
        stack = []
        for i, char in enumerate(text, 1):
            if char in pairs:
                stack.append((char, i))
            elif char in pairs.values():
                if stack and pairs[stack[-1][0]] == char:
                    stack.pop()
                else:
                    notes.append(f"نشانهٔ بدون جفت در جایگاه {i} — {char}")
        notes.extend(f"نشانهٔ باز در جایگاه {i} — {ch}" for ch, i in stack)
        return "\n".join(notes)
    return "\n".join(normalize_persian(line, fix_grammar=True) for line in text.split("\n"))
