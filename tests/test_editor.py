from ravan.core.editor import edit_text


def test_review_and_edit():
    assert len(edit_text("سلام سلام (متن", "review").splitlines()) == 2
    assert edit_text("سلام سلام سلام\nسلام", "repeat") == "سلام\nسلام"
    assert edit_text("میخوام گزارش", "formal") == "می‌خواهم گزارش"
    assert edit_text("حتما\nبنام", "polish") == "حتماً\nبه نام"


def test_mixed_language_editor():
    assert edit_text("salam chetori", "finglish") == "سلام چطوری"
    protected = " VSCode API https://sghl.com user@example.com `sghl`"
    assert edit_text("sghl" + protected, "layout") == "سلام" + protected
    assert edit_text("chetori?" + protected, "finglish") == "چطوری?" + protected


def test_editor_clipboard_modes():
    assert edit_text("one\ntwo\none\n", "unique") == "one\ntwo"
    assert edit_text("b\na", "sort") == "a\nb"
    assert edit_text('{"key": 1}', "paste:json_minify") == '{"key":1}'
