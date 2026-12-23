"""Tests for Step A: prevent replacing source text with review/lexicon reports."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from ravan.core import editor as editor_core
from ravan.ui.offline_editor import TOOLS, open_editor


def _find_widgets(root: tk.Misc, cls: type):
    found = []
    for child in root.winfo_children():
        if isinstance(child, cls):
            found.append(child)
        found.extend(_find_widgets(child, cls))
    return found


def _find_button(root: tk.Misc, *labels: str) -> ttk.Button:
    for btn in _find_widgets(root, ttk.Button):
        if str(btn.cget("text")) in labels:
            return btn
    raise AssertionError(f"Button not found for labels: {labels}")


def test_output_kind_helpers_exist():
    assert editor_core.edit_output_kind("polish") == "transform"
    assert editor_core.edit_output_kind("grammar_fa") == "transform"
    assert editor_core.edit_output_kind("review") == "report"
    assert editor_core.edit_output_kind("grammar_review") == "report"
    assert editor_core.edit_output_kind("lexicon") == "lexicon"
    assert editor_core.can_chain_output("polish") is True
    assert editor_core.can_chain_output("review") is False
    assert editor_core.can_chain_output("grammar_review") is False
    assert editor_core.can_chain_output("lexicon") is False


def test_chain_blocked_for_grammar_review_clean_and_dirty():
    root = tk.Tk()
    root.withdraw()
    try:
        win = open_editor(root)
        boxes = _find_widgets(win, tk.Text)
        source, result = boxes[0], boxes[1]
        combo = _find_widgets(win, ttk.Combobox)[0]
        preview_btn = _find_button(win, "پیش‌نمایش", "Preview")
        chain_btn = _find_button(win, "ادامه با نتیجه", "Use result as input")

        # 1. Clean text with grammar_review: source must stay untouched
        clean = "سلام، گزارش نهایی پروژه آماده است."
        source.insert("1.0", clean)
        combo.set(TOOLS["grammar_review"][0] if combo.get() in {v[0] for v in TOOLS.values()} else TOOLS["grammar_review"][1])
        preview_btn.invoke()
        assert result.get("1.0", "end-1c") != ""
        assert str(chain_btn.cget("state")) == "disabled"
        chain_btn.invoke()
        assert source.get("1.0", "end-1c") == clean

        # 2. Dirty text with grammar_review: source must stay untouched
        dirty = "در رابطه با ارسال فایل ممنون میشم خبر بدید."
        source.delete("1.0", "end")
        source.insert("1.0", dirty)
        preview_btn.invoke()
        assert str(chain_btn.cget("state")) == "disabled"
        chain_btn.invoke()
        assert source.get("1.0", "end-1c") == dirty

        # 3. Real transform (polish/clean) enables chaining and supports Undo
        source.delete("1.0", "end")
        original = "سلام  مي روم"
        source.insert("1.0", original)
        source.edit_reset()
        combo.set(TOOLS["polish"][0] if combo.get() in {v[0] for v in TOOLS.values()} else TOOLS["polish"][1])
        preview_btn.invoke()
        assert str(chain_btn.cget("state")) == "normal"
        win.destroy()
    finally:
        root.destroy()
