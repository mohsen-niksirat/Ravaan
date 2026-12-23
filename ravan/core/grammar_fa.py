"""Persian grammar, preposition, and formal-phrasing helper.

Pure, zero-dependency core module providing conservative rule-based hints for
common Persian preposition mistakes and informal-to-formal phrasing.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class GrammarSuggestion:
    """A single localized grammar or preposition improvement hint."""

    span: str
    replacement: str
    reason_fa: str
    reason_en: str
    category: str = "preposition"


_RULES: tuple[tuple[re.Pattern[str], str, str, str, str], ...] = (
    (
        re.compile(r"\bدر\s+رابطه\s+با\b"),
        "دربارهٔ",
        "در نوشتار رسمی «دربارهٔ» یا «در مورد» روان‌تر از «در رابطه با» است.",
        "In formal Persian, 'دربارهٔ' or 'در مورد' is more natural than 'در رابطه با'.",
        "formal",
    ),
    (
        re.compile(r"\bبر\s+اساس\s+این\s+که\b"),
        "از آن‌جا که",
        "عبارت «از آن‌جا که» یا «چون» روان‌تر و استانداردتر است.",
        "Use 'از آن‌جا که' or 'چون' instead of 'بر اساس این که'.",
        "formal",
    ),
    (
        re.compile(r"\bرا\s+به‌طور\s+کامل\s+در\s+نظر\s+گرفتن\b"),
        "کامل در نظر گرفتن",
        "حذف حشو «به‌طور» جمله را کوتاه‌تر و رسمی‌تر می‌کند.",
        "Removing redundant 'به‌طور' makes the sentence crisper.",
        "style",
    ),
    (
        re.compile(r"\bممنون\s+میشم\b"),
        "سپاسگزار خواهم بود",
        "در مکاتبات اداری «سپاسگزار خواهم بود» لحن رسمی‌تری دارد.",
        "Use 'سپاسگزار خواهم بود' for formal correspondence.",
        "formal",
    ),
    (
        re.compile(r"\bلطفا\s+بهم\b"),
        "لطفاً به من",
        "کاربرد حرف اضافه «به» به‌صورت جدا و «لطفاً» با تنوین استانداردتر است.",
        "Use standard 'لطفاً به من' instead of colloquial 'لطفا بهم'.",
        "preposition",
    ),
    (
        re.compile(r"\bبه\s+من\s+زنگ\s+بزن\b"),
        "با من تماس بگیرید",
        "با فعل «تماس گرفتن» حرف اضافهٔ درست «با» است نه «به».",
        "Use 'با' (with) instead of 'به' (to) with 'تماس گرفتن'.",
        "preposition",
    ),
    (
        re.compile(r"\bاز\s+این\s+بابت\s+متشکرم\b"),
        "بابت این موضوع سپاسگزارم",
        "ساختار رسمی‌تر و روان‌تر برای مکاتبات اداری.",
        "More natural formal closing.",
        "formal",
    ),
    (
        re.compile(r"\bدر\s+خصوص\b"),
        "دربارهٔ",
        "در ویرایش ساده و مدرن، «دربارهٔ» بر «در خصوص» ترجیح دارد.",
        "In clear modern Persian, 'دربارهٔ' is preferred over 'در خصوص'.",
        "formal",
    ),
    (
        re.compile(r"\bبا\s+توضیحات\s+فوق\b"),
        "بر پایهٔ توضیحات بالا",
        "حرف اضافهٔ «بر پایهٔ» یا «طبق» دقیق‌تر است.",
        "Use 'بر پایهٔ توضیحات بالا' or 'طبق توضیحات بالا'.",
        "preposition",
    ),
    (
        re.compile(r"\bنسبت\s+به\s+ارسال\b"),
        "برای ارسال",
        "حرف اضافهٔ «برای» یا مصدر مستقیم روان‌تر از «نسبت به ارسال» است.",
        "Prefer 'برای ارسال' over bureaucratic 'نسبت به ارسال'.",
        "preposition",
    ),
)


def check_persian_grammar(text: str) -> list[GrammarSuggestion]:
    """Return conservative Persian preposition and formal-phrasing suggestions."""
    if not text or not text.strip():
        return []
    suggestions: list[GrammarSuggestion] = []
    for pattern, replacement, reason_fa, reason_en, category in _RULES:
        for match in pattern.finditer(text):
            suggestions.append(
                GrammarSuggestion(
                    span=match.group(0),
                    replacement=replacement,
                    reason_fa=reason_fa,
                    reason_en=reason_en,
                    category=category,
                )
            )
    return suggestions


def apply_grammar_suggestions(text: str) -> str:
    """Apply all rule-based Persian grammar/preposition replacements to `text`."""
    if not text:
        return text
    out = text
    for pattern, replacement, _rfa, _ren, _cat in _RULES:
        out = pattern.sub(replacement, out)
    return out
