"""رسوم ثلاثية الأبعاد ناعمة: رفيق، شارات، وصور كلمات."""

from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "assets" / "illustrations"
_ARABIC = re.compile(r"[\u0621-\u064A\u0671\u064B-\u0652\u0670]+")

# مفاتيح الشخصية المحفوظة في قاعدة البيانات.
COMPANION_IDS = {
    "قطة": "cat",
    "نجم": "star",
    "بطل": "boy_hero",
}

BADGE_IDS = {
    "letters_hero": "dots_hero",
    "harakat_hero": "harakat_hero",
    "madd_hero": "mudud_hero",
}


def _skeleton(text: str) -> str:
    text = unicodedata.normalize("NFC", text or "")
    return "".join(ch for ch in text if "\u0621" <= ch <= "\u064a" or ch in "ءآأؤإئىة")


@lru_cache(maxsize=1)
def _catalog() -> dict:
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    words: dict[str, Path] = {}
    companions: dict[str, dict[str, Path]] = {}
    badges: dict[str, Path] = {}
    for item in manifest["assets"]:
        path = ROOT / item["file"]
        role = item["role"]
        if role == "word":
            words[_skeleton(item["arabic"])] = path
        elif role == "companion":
            companions.setdefault(item["id"], {})[item["variant"]] = path
        elif role == "badge":
            badges[item["id"]] = path
    return {"words": words, "companions": companions, "badges": badges}


def word_image(text: str, max_words: int = 3) -> Path | None:
    """صورة الكلمة إن طابقت النص المشكّل. النصوص الطويلة تبقى بلا صورة."""
    tokens = _ARABIC.findall(text or "")
    if not tokens or len(tokens) > max_words:
        return None
    words = _catalog()["words"]
    whole = _skeleton(text)
    if whole in words:
        return words[whole]
    for token in tokens:
        found = words.get(_skeleton(token))
        if found:
            return found
    return None


def companion_image(name: str, happy: bool = False) -> Path | None:
    art_id = COMPANION_IDS.get(name or "")
    if not art_id:
        return None
    variants = _catalog()["companions"].get(art_id) or {}
    if happy and variants.get("happy"):
        return variants["happy"]
    return variants.get("idle")


def badge_image(badge_key: str) -> Path | None:
    art_id = BADGE_IDS.get(badge_key or "")
    if not art_id:
        return None
    return _catalog()["badges"].get(art_id)
