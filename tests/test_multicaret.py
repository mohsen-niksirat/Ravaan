"""Unit tests for multi-caret snippet expansion parser."""

from __future__ import annotations

from ravan.core.multicaret import parse_multicaret


def test_parse_multicaret_empty_and_plain():
    res = parse_multicaret("")
    assert res.text == ""
    assert res.stops == ()

    plain = parse_multicaret("سلام دنیا")
    assert plain.text == "سلام دنیا"
    assert plain.stops == ()


def test_parse_multicaret_ordered_tabstops():
    res = parse_multicaret("سلام $1، تاریخ: $2 — $0")
    assert res.text == "سلام ، تاریخ:  — "
    assert [s.index for s in res.stops] == [1, 2, 0]
    assert res.stops[0].offset == len("سلام ")
