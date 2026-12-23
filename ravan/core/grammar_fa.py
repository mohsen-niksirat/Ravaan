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
    start: int = 0
    end: int = 0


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
    (
        re.compile(r"\bدر\s+مورد\s+این\s+که\b"),
        "دربارهٔ این‌که",
        "کاربرد «دربارهٔ این‌که» با نیم‌فاصله استانداردتر است.",
        "Use 'دربارهٔ این‌که' with ZWNJ.",
        "style",
    ),
    (
        re.compile(r"\bبه\s+علت\s+این\s+که\b"),
        "زیرا",
        "در ویرایش ساده «زیرا» یا «چون» روان‌تر از «به علت این که» است.",
        "Prefer 'زیرا' or 'چون' over 'به علت این که'.",
        "formal",
    ),
    (
        re.compile(r"\bاقدام\s+به\s+بررسی\b"),
        "بررسی",
        "حذف «اقدام به» جمله را کوتاه‌تر و دقیق‌تر می‌کند.",
        "Replace verbose 'اقدام به بررسی' with 'بررسی'.",
        "style",
    ),
    (
        re.compile(r"\bمی‌توان\s+گفت\s+که\b"),
        "می‌توان گفت",
        "حذف «که» زائد جمله را روان‌تر می‌کند.",
        "Drop redundant 'که' after 'می‌توان گفت'.",
        "style",
    ),
    (
        re.compile(r"\bدر\s+حال\s+حاضر\s+فعلاً\b"),
        "اکنون",
        "ترکیب «در حال حاضر فعلاً» حشو است؛ از «اکنون» استفاده کنید.",
        "Remove redundant phrase; use 'اکنون'.",
        "style",
    ),
    (
        re.compile(r"\bخواهش\s+میکنم\b"),
        "خواهش می‌کنم",
        "پیشوند «می» باید با نیم‌فاصله نوشته شود.",
        "Insert ZWNJ in 'می‌کنم'.",
        "zwnj",
    ),
    (
        re.compile(r"\bبازم\b"),
        "باز هم",
        "در نوشتار رسمی «باز هم» به‌صورت دو واژه جدا نوشته می‌شود.",
        "Use formal 'باز هم' instead of colloquial 'بازم'.",
        "formal",
    ),
    (
        re.compile(r"\bمیتونید\b"),
        "می‌توانید",
        "در نوشتار رسمی «می‌توانید» با نیم‌فاصله استاندارد است.",
        "Use formal 'می‌توانید' instead of colloquial 'میتونید'.",
        "formal",
    ),
    (
        re.compile(r"\bباید\s+به\s+یاد\s+داشت\s+که\b"),
        "باید توجه داشت که",
        "عبارت «باید توجه داشت که» در متن رسمی دقیق‌تر است.",
        "Use 'باید توجه داشت که' in formal writing.",
        "formal",
    ),
    (
        re.compile(r"\bدر\s+راستای\s+این\b"),
        "برای این",
        "در ویرایش ساده «برای این» یا «در جهت این» روان‌تر است.",
        "Prefer 'برای این' over bureaucratic 'در راستای این'.",
        "preposition",
    ),
)


def resolve_overlaps(suggestions: list[GrammarSuggestion]) -> list[GrammarSuggestion]:
    """Return non-overlapping suggestions sorted by start offset (longest span wins ties)."""
    ordered = sorted(suggestions, key=lambda s: (s.start, -(s.end - s.start)))
    resolved: list[GrammarSuggestion] = []
    last_end = -1
    for item in ordered:
        if item.start >= last_end:
            resolved.append(item)
            last_end = item.end
    return resolved


def check_persian_grammar(
    text: str,
    *,
    include_style: bool = True,
) -> list[GrammarSuggestion]:
    """Return conservative, non-overlapping Persian grammar suggestions with exact spans."""
    if not text or not text.strip():
        return []
    suggestions: list[GrammarSuggestion] = []
    for pattern, replacement, reason_fa, reason_en, category in _RULES:
        if not include_style and category in ("style", "formal"):
            continue
        for match in pattern.finditer(text):
            suggestions.append(
                GrammarSuggestion(
                    span=match.group(0),
                    replacement=replacement,
                    reason_fa=reason_fa,
                    reason_en=reason_en,
                    category=category,
                    start=match.start(),
                    end=match.end(),
                )
            )
    return resolve_overlaps(suggestions)


def apply_selected_suggestions(text: str, suggestions: list[GrammarSuggestion]) -> str:
    """Apply only the provided non-overlapping suggestions using exact `(start, end)` spans."""
    if not text or not suggestions:
        return text
    out = text
    for item in sorted(resolve_overlaps(suggestions), key=lambda s: s.start, reverse=True):
        if 0 <= item.start <= item.end <= len(out) and out[item.start : item.end] == item.span:
            out = out[: item.start] + item.replacement + out[item.end :]
    return out


def apply_grammar_suggestions(text: str, *, include_style: bool = True) -> str:
    """Apply all non-overlapping rule-based Persian grammar/preposition replacements."""
    if not text:
        return text
    return apply_selected_suggestions(text, check_persian_grammar(text, include_style=include_style))


def format_grammar_review(text: str, *, persian: bool = True) -> str:
    """Format an interactive review report of grammar/preposition suggestions."""
    hints = check_persian_grammar(text)
    if not hints:
        return "پیشنهادی برای اصلاح یافت نشد." if persian else "No grammar suggestions found."
    lines: list[str] = []
    for idx, hint in enumerate(hints, 1):
        reason = hint.reason_fa if persian else hint.reason_en
        lines.append(f"{idx}. «{hint.span}» ← «{hint.replacement}» ({hint.category})\n   {reason}")
    return "\n".join(lines)
