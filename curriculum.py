"""منهج سامي يقرأ — مستويات متدرجة صريحة."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).parent / "data"


def load_json(name: str) -> dict[str, Any]:
    path = DATA_DIR / name
    with open(path, encoding="utf-8") as f:
        return json.load(f)


LETTERS = load_json("letters.json")
WORDS = load_json("words.json")
TEXTS = load_json("texts.json")

COMPANIONS = {
    "قطة": {"emoji": "🐱", "cheer": "مياو! أحسنت يا بطلي"},
    "نجم": {"emoji": "⭐", "cheer": "لمع نجمك!"},
    "بطل": {"emoji": "🦸", "cheer": "أنت بطل القراءة!"},
    "أسد": {"emoji": "🦁", "cheer": "زئير الشجاعة!"},
    "فراشة": {"emoji": "🦋", "cheer": "رفرفت بنجاح!"},
}

# بنية الجلسة اليومية (دقائق)
SESSION_PLAN = [
    {"key": "warm_visual", "title": "تمييز بصري/صوتي", "minutes": 2, "icon": "👀"},
    {"key": "phonemic", "title": "وعي صوتي ومقاطع", "minutes": 3, "icon": "🔤"},
    {"key": "reading", "title": "قراءة كلمات وجمل", "minutes": 5, "icon": "📖"},
    {"key": "repeated", "title": "قراءة متكررة", "minutes": 3, "icon": "🔁"},
    {"key": "reward", "title": "مكافأة ومراجعة", "minutes": 2, "icon": "🌟"},
]

LEVELS: list[dict[str, Any]] = [
    {
        "id": 1,
        "key": "similar_letters",
        "name": "تمييز الحروف المتشابهة",
        "page": "letters",
        "icon": "🔤",
        "goal": "أفرّق بين الحروف المتشابهة بالنظر والنقاط.",
        "child_explain": "بعض الحروف تشبه بعضًا. ننظر للنقاط والشكل بهدوء.",
        "success_rule": {"min_accuracy": 0.85, "min_exercises": 12},
        "exercise_types": ["similar_letter_pick", "similar_word_pick", "visual_spot"],
        "session_focus": ["warm_visual", "phonemic", "reading"],
        "badge": "بطل الحروف",
        "badge_key": "letters_hero",
    },
    {
        "id": 2,
        "key": "short_harakat",
        "name": "الحركات القصيرة",
        "page": "harakat",
        "icon": "َُِ",
        "goal": "أعرف الفتحة والضمة والكسرة والسكون.",
        "child_explain": "الحركة الصغيرة تغيّر صوت الحرف. نقرأ ببطء ونستمع للصوت.",
        "success_rule": {"min_accuracy": 0.85, "min_exercises": 12},
        "exercise_types": ["haraka_identify", "haraka_compare", "read_aloud_prompt"],
        "session_focus": ["warm_visual", "phonemic", "reading"],
        "badge": "بطل الحركات",
        "badge_key": "harakat_hero",
    },
    {
        "id": 3,
        "key": "madd",
        "name": "المدود",
        "page": "madd",
        "icon": "〰️",
        "goal": "أفرّق بين الصوت القصير والصوت الطويل.",
        "child_explain": "المد يجعل الصوت أطول: ا، و، ي، ى.",
        "success_rule": {"min_accuracy": 0.85, "min_exercises": 12},
        "exercise_types": ["madd_compare", "madd_pick_long", "madd_pick_short"],
        "session_focus": ["warm_visual", "phonemic", "reading"],
        "badge": "بطل المدود",
        "badge_key": "madd_hero",
    },
    {
        "id": 4,
        "key": "sukun_shadda",
        "name": "السكون والشدة",
        "page": "sukun",
        "icon": "ّْ",
        "goal": "أقرأ السكون والشدة بوضوح.",
        "child_explain": "السكون يعني حرف بلا حركة. الشدة تعني نقرأ الحرف بقوة.",
        "success_rule": {"min_accuracy": 0.8, "min_exercises": 10},
        "exercise_types": ["sukun_spot", "shadda_spot", "sukun_shadda_read"],
        "session_focus": ["warm_visual", "phonemic", "reading"],
        "badge": "بطل الشدة",
        "badge_key": "shadda_hero",
    },
    {
        "id": 5,
        "key": "words_syllables",
        "name": "الكلمات والمقاطع",
        "page": "words",
        "icon": "🧩",
        "goal": "أقسّم الكلمة إلى مقاطع وأقرأها بهدوء.",
        "child_explain": "نقطع الكلمة قطعة قطعة ثم نجمعها.",
        "success_rule": {"min_accuracy": 0.8, "min_exercises": 12},
        "exercise_types": ["syllable_blend", "syllable_blend", "word_meaning", "word_build"],
        "session_focus": ["phonemic", "reading", "repeated"],
        "badge": "بطل المقاطع",
        "badge_key": "syllable_hero",
    },
    {
        "id": 6,
        "key": "short_sentences",
        "name": "جمل قصيرة مشكّلة",
        "page": "texts",
        "icon": "📝",
        "goal": "أقرأ جملة قصيرة بوضوح وأفهم معناها.",
        "child_explain": "نقرأ الكلمة ثم الجملة، ونفهم ماذا تقول.",
        "success_rule": {"min_accuracy": 0.8, "min_exercises": 10},
        "exercise_types": ["sentence_read", "sentence_comprehension", "sentence_order"],
        "session_focus": ["phonemic", "reading", "repeated"],
        "badge": "بطل الجمل",
        "badge_key": "sentence_hero",
    },
    {
        "id": 7,
        "key": "fluency_bridge",
        "name": "جسر الطلاقة",
        "page": "fluency",
        "icon": "🎯",
        "goal": "أقرأ جملًا أطول بهدوء دون تخمين.",
        "child_explain": "لا نخمّن. ننظر لكل حرف وحركة.",
        "success_rule": {"min_accuracy": 0.8, "min_exercises": 10},
        "exercise_types": ["sentence_read", "sentence_comprehension", "anti_guess"],
        "session_focus": ["warm_visual", "reading", "repeated"],
        "badge": "بطل التركيز",
        "badge_key": "focus_hero",
    },
    {
        "id": 8,
        "key": "short_texts",
        "name": "نصوص قصيرة مشكّلة",
        "page": "passages",
        "icon": "📖",
        "goal": "أقرأ نصًا من 30–50 كلمة وأجيب عن أسئلة فهم.",
        "child_explain": "نقرأ النص ثلاث مرات: بهدوء، ثم أوضح، ثم أسرع قليلًا.",
        "success_rule": {"min_accuracy": 0.75, "min_exercises": 8},
        "exercise_types": ["passage_read", "passage_comprehension", "repeated_reading"],
        "session_focus": ["reading", "repeated", "reward"],
        "badge": "بطل النصوص",
        "badge_key": "text_hero",
    },
    {
        "id": 9,
        "key": "review_mastery",
        "name": "مراجعة وإتقان",
        "page": "review",
        "icon": "🌟",
        "goal": "أراجع أخطائي القديمة وأثبت صحتي.",
        "child_explain": "نعود لما أخطأنا فيه لنصبح أقوى.",
        "success_rule": {"min_accuracy": 0.9, "min_exercises": 10},
        "exercise_types": ["mixed_review", "weak_items", "repeated_reading"],
        "session_focus": ["warm_visual", "reading", "repeated", "reward"],
        "badge": "بطل النجوم",
        "badge_key": "stars_hero",
    },
]


def page_for_level(level_id: int) -> str:
    return get_level(level_id).get("page", "home")


def level_id_for_page(page: str) -> int | None:
    for lvl in LEVELS:
        if lvl.get("page") == page:
            return lvl["id"]
    return None


def get_level(level_id: int) -> dict[str, Any]:
    for lvl in LEVELS:
        if lvl["id"] == level_id:
            return lvl
    return LEVELS[0]


def get_level_by_key(key: str) -> dict[str, Any] | None:
    for lvl in LEVELS:
        if lvl["key"] == key:
            return lvl
    return None


def next_level_id(level_id: int) -> int | None:
    ids = [l["id"] for l in LEVELS]
    if level_id not in ids:
        return ids[0]
    idx = ids.index(level_id)
    if idx + 1 < len(ids):
        return ids[idx + 1]
    return None


def suggest_level_from_assessment(scores: dict[str, float]) -> int:
    """
    scores: similar, harakat, madd, words, sentences — نسب من 0 إلى 1
    """
    similar = scores.get("similar", 0)
    harakat = scores.get("harakat", 0)
    madd = scores.get("madd", 0)
    words = scores.get("words", 0)
    sentences = scores.get("sentences", 0)

    if similar < 0.7:
        return 1
    if harakat < 0.7:
        return 2
    if madd < 0.7:
        return 3
    if words < 0.7:
        return 5
    if sentences < 0.7:
        return 6
    if min(similar, harakat, madd, words, sentences) >= 0.85:
        return 8
    return 4


ASSESSMENT_BLUEPRINT = [
    {
        "section": "similar",
        "title": "الحروف المتشابهة",
        "count": 6,
        "type": "similar_letter_pick",
    },
    {
        "section": "harakat",
        "title": "الحركات",
        "count": 5,
        "type": "haraka_identify",
    },
    {
        "section": "madd",
        "title": "المدود",
        "count": 4,
        "type": "madd_compare",
    },
    {
        "section": "words",
        "title": "قراءة كلمات",
        "count": 4,
        "type": "word_meaning",
    },
    {
        "section": "sentences",
        "title": "جمل قصيرة",
        "count": 3,
        "type": "sentence_comprehension",
    },
]


POSITIVE_FEEDBACK = {
    "correct": [
        "أحسنت!",
        "يا بطل!",
        "قراءة جميلة!",
        "نجمة جديدة!",
        "أنت تتحسن كل يوم!",
    ],
    "retry": [
        "محاولة جميلة",
        "قرّبنا أكثر",
        "لنجرب مرة أخرى بهدوء",
        "انظر جيدًا ثم أجب",
        "خذ نفسًا… أنت قادر",
    ],
}


def feedback_message(is_correct: bool, index: int = 0) -> str:
    pool = POSITIVE_FEEDBACK["correct" if is_correct else "retry"]
    return pool[index % len(pool)]
