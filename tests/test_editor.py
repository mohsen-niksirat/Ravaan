from ravan.core.editor import edit_text


def test_review_and_edit():
    assert len(edit_text("سلام سلام (متن", "review").splitlines()) == 2
    assert edit_text("سلام سلام سلام\nسلام", "repeat") == "سلام\nسلام"
    assert edit_text("میخوام گزارش", "formal") == "می‌خواهم گزارش"
    assert edit_text("حتما\nبنام", "polish") == "حتماً\nبه نام"
