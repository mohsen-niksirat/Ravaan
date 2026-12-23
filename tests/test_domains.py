"""Unit tests for offline domain dictionaries."""

from __future__ import annotations

from ravan.core.domains import available_domains, merge_domain_words


def test_available_domains():
    domains = available_domains()
    assert set(domains) == {"coding", "medical", "legal", "official"}


def test_merge_domain_words_deduplicates_and_ignores_unknown():
    words = merge_domain_words(["coding", "official", "legal", "unknown"])
    assert "الگوریتم" in words
    assert "قرارداد" in words
    assert "ابلاغ" in words
    assert words.count("ابلاغ") == 1
