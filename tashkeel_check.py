"""يفحص أن كلمات الطفل العربية مشكّلة تشكيلًا كاملًا."""

from __future__ import annotations

import re

from syllables import (
    DAMMA,
    FATHA,
    KASRA,
    SOLAR,
    TANWEEN_FATH,
    WASL_ALEF,
    tokenize,
)

# حروف وكلمات يقرؤها الطفل في واجهة التقطيع والجلسة.
CHILD_UI = [
    "اِقْرَأِ الْمَقَاطِعَ",
    "أَظْهِرِ الْكَلِمَةَ",
    "قَرَأَهَا صَحَّ",
    "يَحْتَاجُ مُسَاعَدَةً",
    "صَفِّقْ",
    "أَحْسَنْتَ",
    "سَنُرَاجِعُهَا بِهُدُوءٍ",
    "مَرْحَبًا",
    "دَرْسُ الْيَوْمِ",
    "اِبْدَأْ",
    "اِبْدَأِ التَّعَارُفَ",
    "قِسْمُ التَّقْطِيعِ",
    "اِبْدَأِ التَّقْطِيعَ",
    "خَرِيطَةُ الدُّرُوسِ",
    "جَلْسَةُ الْيَوْمِ",
    "الرَّئِيسِيَّةُ",
    "تَقَدُّمِي",
    "وَضْعُ الْوَالِدِ",
    "يُفْتَحُ بَعْدَ الدَّرْسِ السَّابِقِ",
    "أَنْهَيْتُ الدَّرْسَ",
    "الدَّرْسُ التَّالِي",
    "رُجُوعٌ",
    "كَلِمَةٌ",
    "تَمْرِينٌ",
    "مِنْ",
    "أَنَا تَعِبْتُ",
]

_WORD = re.compile(r"[\u0621-\u063A\u0641-\u064A\u0671\u064B-\u0652\u0670]+")


def arabic_words(text: str) -> list[str]:
    return _WORD.findall(text or "")


def missing_diacritics(word: str) -> list[str]:
    """حروف ينقصها حركة أو سكون أو شدة مع حركة. الحرف المفرد معفى."""
    tokens = tokenize(word)
    if len(tokens) == 1 and not tokens[0].marks and not tokens[0].vowel and not tokens[0].shadda:
        return []
    issues: list[str] = []
    for i, tok in enumerate(tokens):
        if tok.base == "آ":
            continue
        if tok.vowel or tok.sukun:
            continue
        if tok.shadda:
            issues.append(tok.base + "ّ")
            continue
        prev = tokens[i - 1] if i else None
        nxt = tokens[i + 1] if i + 1 < len(tokens) else None
        if tok.base == "ى":
            continue
        if tok.base == "ا":
            if i == 0:
                continue
            if prev and (prev.vowel == FATHA or prev.tanween == TANWEEN_FATH):
                continue
            if prev and prev.base == "و":
                continue
            if prev and prev.base == "ل" and prev.vowel == KASRA:
                continue
            if nxt and nxt.base == "ل":
                continue
            issues.append("ا")
            continue
        if tok.base == "و" and prev and prev.vowel == DAMMA and not prev.tanween:
            continue
        if tok.base == "ي" and prev and prev.vowel == KASRA and not prev.tanween:
            continue
        if tok.base == "ل" and nxt and nxt.base in SOLAR and nxt.shadda:
            continue
        issues.append(tok.base)
    return issues


def problems_in_text(text: str) -> list[str]:
    found: list[str] = []
    for word in arabic_words(text):
        bad = missing_diacritics(word)
        if bad:
            found.append(f"{word} ({'، '.join(bad)})")
    return found
