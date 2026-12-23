"""Unit tests for the Persian grammar and preposition helper."""

from __future__ import annotations

from ravan.core.grammar_fa import apply_grammar_suggestions, check_persian_grammar


def test_empty_input():
    assert check_persian_grammar("") == []
    assert check_persian_grammar("   ") == []
    assert apply_grammar_suggestions("") == ""


def test_preposition_and_formal_detection():
    text = "در رابطه با پروژه لطفا بهم خبر بده و نسبت به ارسال فایل اقدام کن."
    hints = check_persian_grammar(text)
    spans = {h.span for h in hints}
    assert "در رابطه با" in spans
    assert "لطفا بهم" in spans
    assert "نسبت به ارسال" in spans

    updated = apply_grammar_suggestions(text)
    assert "دربارهٔ" in updated
    assert "لطفاً به من" in updated
    assert "برای ارسال" in updated
    assert "در رابطه با" not in updated


def test_clean_text_has_no_false_positives():
    text = "سلام، گزارش نهایی پروژه آماده است و دربارهٔ زمان جلسه هماهنگ می‌کنیم."
    assert check_persian_grammar(text) == []
    assert apply_grammar_suggestions(text) == text


def test_editor_integration():
    from ravan.core.editor import edit_text

    out = edit_text("در رابطه با ارسال فایل ممنون میشم خبر بدید.", "grammar_fa")
    assert "دربارهٔ" in out
    assert "سپاسگزار خواهم بود" in out

    review = edit_text("به علت این که زمان کم است میتونید اقدام به بررسی کنید.", "grammar_review")
    assert "زیرا" in review
    assert "می‌توانید" in review
    assert "بررسی" in review


def test_exact_spans_multiple_occurrences_and_style_filter():
    from ravan.core.grammar_fa import (
        GrammarSuggestion,
        apply_selected_suggestions,
        resolve_overlaps,
    )

    text = "در رابطه با الف و در رابطه با ب"
    hints = check_persian_grammar(text)
    assert len(hints) == 2
    assert text[hints[0].start : hints[0].end] == "در رابطه با"
    assert text[hints[1].start : hints[1].end] == "در رابطه با"
    # Apply only the second occurrence
    only_second = apply_selected_suggestions(text, [hints[1]])
    assert only_second == "در رابطه با الف و دربارهٔ ب"
    # Filter out style/formal rules
    assert check_persian_grammar(text, include_style=False) == []
    # Overlap resolution keeps longest span starting first
    a = GrammarSuggestion("در رابطه", "x", "", "", "style", 0, 8)
    b = GrammarSuggestion("در رابطه با", "y", "", "", "style", 0, 11)
    assert resolve_overlaps([a, b]) == [b]
