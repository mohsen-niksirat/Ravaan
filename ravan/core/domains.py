"""Offline domain-specific bilingual vocabulary packs for Ravaan predictor."""

from __future__ import annotations

DOMAIN_LISTS: dict[str, tuple[str, ...]] = {
    "coding": (
        "الگوریتم", "معماری", "کامپایلر", "دیباگ", "مخزن", "اسکریپت", "دیتابیس",
        "ریپازیتوری", "اندپوینت", "کش", "تست", "بهینه‌سازی", "تایپ", "پروتکل",
        "algorithm", "refactor", "endpoint", "pipeline", "middleware", "telemetry",
    ),
    "medical": (
        "تشخیص", "درمان", "نسخه", "بیمار", "آزمایش", "معاینه", "دارو", "پیگیری",
        "علائم", "فشارخون", "کلینیک", "ارجاع", "سونوگرافی", "پزشک", "بیماری",
    ),
    "legal": (
        "قرارداد", "تبصره", "ماده", "دادخواست", "وکالت", "تعهد", "طرفین", "امضا",
        "محرمانه", "منازعه", "داوری", "حقوقی", "اسناد", "لایحه", "ابلاغ",
    ),
    "official": (
        "استحضار", "مقتضی", "احتراماً", "پیوست", "هماهنگی", "بخشنامه", "صورت‌جلسه",
        "ابلاغ", "موافقت", "دستور", "ارجاع", "مکاتبات", "پیرو", "تقدیم", "سپاسگزارم",
    ),
}


def available_domains() -> tuple[str, ...]:
    """Return all supported offline domain dictionary keys."""
    return tuple(DOMAIN_LISTS.keys())


def merge_domain_words(enabled_domains: list[str] | tuple[str, ...]) -> tuple[str, ...]:
    """Return deduplicated words for the requested offline domain packs."""
    seen: dict[str, None] = {}
    for domain in enabled_domains:
        for word in DOMAIN_LISTS.get(domain, ()):
            seen.setdefault(word, None)
    return tuple(seen.keys())
