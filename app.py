"""
سامي يقرأ — تطبيق تفاعلي لتعليم القراءة العربية للأطفال
مخصص للكمبيوتر (سطح المكتب) عبر Streamlit محليًا.
"""

from __future__ import annotations

import random
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

import audio
import database as db
import exercises
import illustrations
import progress
import syllables
from curriculum import (
    COMPANIONS,
    LEVELS,
    TEXTS,
    WORDS,
    get_level,
    next_level_id,
    page_for_level,
    suggest_level_from_assessment,
)
from tashkeel import colorize_arabic, legend_html

# ─────────────────────────────────────────────
# إعداد الصفحة والأنماط
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="سامي يقرأ",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<style>
@font-face { font-family: "Cairo"; src: url("/app/static/fonts/cairo-arabic-400.woff2") format("woff2"); font-weight: 400; font-display: swap; }
@font-face { font-family: "Cairo"; src: url("/app/static/fonts/cairo-arabic-700.woff2") format("woff2"); font-weight: 700; font-display: swap; }
@font-face { font-family: "Cairo"; src: url("/app/static/fonts/cairo-arabic-800.woff2") format("woff2"); font-weight: 800; font-display: swap; }
@font-face { font-family: "Tajawal"; src: url("/app/static/fonts/tajawal-arabic-400.woff2") format("woff2"); font-weight: 400; font-display: swap; }
@font-face { font-family: "Tajawal"; src: url("/app/static/fonts/tajawal-arabic-700.woff2") format("woff2"); font-weight: 700; font-display: swap; }
@font-face { font-family: "Tajawal"; src: url("/app/static/fonts/tajawal-arabic-800.woff2") format("woff2"); font-weight: 800; font-display: swap; }

html, body, [class*="css"], .stApp, .stMarkdown, .stText, button, input, textarea, select {
  font-family: "Cairo", "Tajawal", "Noto Naskh Arabic", "Noto Sans Arabic", "Segoe UI", Tahoma, sans-serif !important;
}
.stApp { background: #F7F6F3; direction: rtl; text-align: right; color: #1E2A32; }
div[data-testid="stMainBlockContainer"] { max-width: 840px; padding-top: 2.2rem; padding-bottom: 4rem; }
h1, h2, h3 { font-weight: 800 !important; color: #1E2A32 !important; }
header[data-testid="stHeader"] { background: transparent !important; }
footer { display: none; }

div[data-testid="stSidebar"] { background: #FFFFFF; border-left: 1px solid #E4E0D8; }
div[data-testid="stSidebar"] button[data-testid^="stBaseButton"] {
  min-height: 3.35rem !important; font-size: 1.22rem !important; font-weight: 700 !important;
  border-radius: 14px !important; background: #FFFFFF !important; color: #1E2A32 !important;
  border: 1px solid #E4E0D8 !important; box-shadow: none !important;
}
div[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] {
  background: #E7F3EF !important; border-color: #2F6F62 !important; color: #1E2A32 !important;
}

.page-title { font-size: 2.15rem; font-weight: 800; color: #1E2A32; margin: 0 0 0.35rem; line-height: 1.35; }
.lead { font-size: 1.35rem; font-weight: 600; color: #3E4C55; line-height: 1.7; margin: 0.3rem 0 0.8rem; }
.map-title { font-size: 1.85rem; font-weight: 800; color: #1E2A32; line-height: 1.4; }
.map-sub { display: block; margin-top: 0.35rem; color: #5C6B73; font-size: 1.15rem; font-weight: 600; line-height: 1.6; }
.star-line { font-size: 1.7rem; letter-spacing: 0.15rem; margin-top: 0.55rem; }
.lock-note { color: #5C6B73; font-size: 1.25rem; font-weight: 700; padding: 0.35rem 0 0.2rem; }
.bar { height: 8px; background: #EEEAE4; border-radius: 99px; margin-top: 0.55rem; overflow: hidden; }
.bar-fill { height: 100%; background: #2F6F62; border-radius: 99px; }

.hero-card, .soft-card, .lesson-card, .plan-box, .companion-card, .stat-card, .action-row-card, .card-print, .lesson-nav {
  background: #FFFFFF; color: #1E2A32; border: 1px solid #E4E0D8; border-radius: 20px;
  box-shadow: 0 8px 24px rgba(30, 42, 50, 0.05); padding: 1.15rem 1.25rem; margin: 0.55rem 0 1rem;
}
.hero-card h1, .hero-card p { color: #1E2A32 !important; text-shadow: none; }
.hero-card::after { content: none; }
.hero-card h1 { font-size: 2.2rem; }
.hero-card p { font-size: 1.25rem; font-weight: 700; }
.soft-card.mint, .soft-card.sky, .soft-card.rose, .soft-card.lemon,
.lesson-card.c1, .lesson-card.c2, .lesson-card.c3, .lesson-card.c4, .lesson-card.current, .plan-active {
  background: #FFFFFF; border-color: #E4E0D8; box-shadow: 0 8px 24px rgba(30, 42, 50, 0.05);
}
.lesson-card { font-size: 1.45rem; font-weight: 800; }
.lesson-card .emoji { font-size: 1.8rem; }
.lesson-card .sub { font-size: 1.05rem; color: #5C6B73; }
.companion { font-size: 3.4rem; text-align: center; line-height: 1.1; }
.companion-card { text-align: center; }
div[data-testid="stImage"] img { border-radius: 18px; background: #fff; }
.stat-card { text-align: center; }
.stat-card .label { color: #5C6B73; font-weight: 700; font-size: 1.05rem; }
.stat-card .value { color: #1E2A32; font-weight: 800; font-size: 1.7rem; }
.section-title { font-size: 1.8rem; font-weight: 800; color: #1E2A32; background: transparent; border: none; box-shadow: none; padding: 0; }
.goal-chip { display: inline-block; background: #E7F3EF; color: #1E2A32; border-radius: 999px; padding: 0.45rem 0.9rem; font-weight: 800; font-size: 1.2rem; }
.feedback-ok, .feedback-try { background: #FFFFFF; border: 1px solid #E4E0D8; border-radius: 18px; padding: 1rem 1.15rem; font-size: 1.35rem; font-weight: 800; box-shadow: 0 8px 24px rgba(30,42,50,0.05); color: #1E2A32; }
.timer-box { background: #FFFFFF; border: 1px solid #E4E0D8; border-radius: 16px; padding: 0.7rem 1rem; text-align: center; font-weight: 800; font-size: 1.25rem; }
.badge-pill { display: inline-block; background: #F4F1E8; border-radius: 999px; padding: 0.35rem 0.75rem; margin: 0.2rem; font-weight: 800; }
.star-row { font-size: 1.8rem; text-align: center; }
.big-letter, .word-display, .passage-display, .joined-word {
  background: #FFFFFF; border: 1px solid #E4E0D8; border-radius: 22px;
  box-shadow: 0 8px 24px rgba(30,42,50,0.05); text-align: center; margin: 0.8rem 0 1rem;
}
.big-letter { font-size: 7rem; font-weight: 800; line-height: 1.25; padding: 0.6rem; }
.word-display, .joined-word { font-size: 4.6rem; font-weight: 800; line-height: 1.7; padding: 1rem 0.6rem; }
.passage-display { font-size: 2.5rem; font-weight: 700; line-height: 2.15; padding: 1.2rem; text-align: right; }
.syl-row { display: flex; flex-direction: row; flex-wrap: wrap; justify-content: center; gap: 0.9rem; direction: rtl; margin: 0.8rem 0 1rem; }
.syl-card {
  min-width: 6.2rem; min-height: 6.6rem; padding: 0.6rem 0.9rem; background: #FFFFFF;
  border: 1px solid #E4E0D8; border-radius: 20px; box-shadow: 0 8px 24px rgba(30,42,50,0.05);
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  font-size: 3.1rem; font-weight: 800; line-height: 1.35;
}
.syl-card.active { border-color: #2F6F62; box-shadow: 0 0 0 3px rgba(47,111,98,0.16); }
.syl-hint { display: block; margin-top: 0.15rem; font-size: 0.38em; color: #5C6B73; font-weight: 700; }
.silent, .silent * { color: #B0B6BC !important; }
div[data-testid="stVerticalBlockBorderWrapper"] {
  background: #FFFFFF; border: 1px solid #E4E0D8 !important; border-radius: 22px !important;
  box-shadow: 0 8px 24px rgba(30,42,50,0.05); padding: 0.85rem 1rem 1rem; margin-bottom: 1.15rem;
}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.is-locked) { background: #F3F2EF; box-shadow: none; }
div[data-testid="stVerticalBlockBorderWrapper"]:has(.is-current) { border-color: #2F6F62 !important; }
div[data-testid="stMain"] button[data-testid="stBaseButton-primary"],
div[data-testid="stMain"] button[data-testid="stBaseButton-secondary"] {
  min-height: 5.1rem !important; font-size: 1.9rem !important; font-weight: 800 !important;
  border-radius: 16px !important; white-space: normal !important; line-height: 1.35 !important;
}
div[data-testid="stMain"] button[data-testid="stBaseButton-primary"] {
  background: #2F6F62 !important; color: #FFFFFF !important; border: none !important;
  box-shadow: 0 8px 18px rgba(47,111,98,0.16) !important;
}
div[data-testid="stMain"] button[data-testid="stBaseButton-secondary"] {
  background: #FFFFFF !important; color: #1E2A32 !important; border: 1px solid #E4E0D8 !important;
  box-shadow: 0 6px 16px rgba(30,42,50,0.04) !important;
}
div[data-testid="stMain"] button[data-testid="stBaseButton-tertiary"] {
  min-height: 3.3rem !important; font-size: 1.3rem !important; font-weight: 700 !important;
  color: #2F6F62 !important; background: transparent !important; border: none !important;
}
div[data-testid="stMetric"] { background: #fff; border: 1px solid #E4E0D8; border-radius: 16px; padding: 0.5rem 0.7rem; }
.stAlert { border-radius: 16px !important; }
@media (max-width: 720px) {
  div[data-testid="stMainBlockContainer"] { padding-left: 0.7rem; padding-right: 0.7rem; }
  .page-title, .map-title { font-size: 1.6rem; }
  .word-display, .joined-word { font-size: 2.8rem; }
  .big-letter { font-size: 4.4rem; }
  .passage-display { font-size: 1.55rem; }
  .syl-card { font-size: 2.2rem; min-width: 4.4rem; min-height: 4.8rem; }
  div[data-testid="stMain"] button[data-testid="stBaseButton-primary"],
  div[data-testid="stMain"] button[data-testid="stBaseButton-secondary"] {
    min-height: 4.4rem !important; font-size: 1.45rem !important;
  }
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

# صفحات الدروس المنهجية
LESSON_PAGES = {lvl["page"] for lvl in LEVELS}


# ─────────────────────────────────────────────
# حالة الجلسة
# ─────────────────────────────────────────────

def init_state() -> None:
    db.init_db()
    audio.ensure_sounds()
    child = db.get_child()
    defaults = {
        "page": "home",
        "child_name": child.get("name", "سامي"),
        "companion": child.get("companion", "قطة"),
        "level_id": child.get("current_level", 1),
        "session_active": False,
        "session_started_at": None,
        "session_db_id": None,
        "session_block": 0,
        "session_exercises": [],
        "exercise_index": 0,
        "exercises_done": 0,
        "correct_count": 0,
        "session_stars": 0,
        "last_feedback": None,
        "attempts": 1,
        "tired": False,
        "assessment_items": [],
        "assessment_index": 0,
        "assessment_scores": {},
        "assessment_answers": [],
        "rr_passage": None,
        "rr_round": 1,
        "rr_start": None,
        "rr_results": [],
        "show_parent": False,
        "sound_enabled": bool(int(child.get("sound_on", 1))),
        "parent_pin_ok": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def reset_practice(keep_stars: bool = False) -> None:
    """إيقاف التمرين الحالي بهدوء للسماح بالانتقال لدرس آخر."""
    if st.session_state.get("session_active") and st.session_state.get("session_db_id"):
        # احفظ ما أُنجز دون إجبار الانتقال لشاشة التقدم
        try:
            progress.finish_session(
                {
                    "session_started_at": st.session_state.get("session_started_at"),
                    "exercises_done": st.session_state.get("exercises_done", 0),
                    "correct_count": st.session_state.get("correct_count", 0),
                    "session_stars": st.session_state.get("session_stars", 0),
                    "tired": False,
                    "session_db_id": st.session_state.get("session_db_id"),
                }
            )
        except Exception:
            pass
    st.session_state.session_active = False
    st.session_state.session_exercises = []
    st.session_state.exercise_index = 0
    st.session_state.session_started_at = None
    st.session_state.session_db_id = None
    st.session_state.last_feedback = None
    st.session_state.attempts = 1
    st.session_state.rr_passage = None
    st.session_state.rr_round = 1
    st.session_state.rr_results = []
    st.session_state.rr_start = None
    if not keep_stars:
        st.session_state.exercises_done = 0
        st.session_state.correct_count = 0
        st.session_state.session_stars = 0


def go(page: str, *, clear_practice: bool = True) -> None:
    """الانتقال لصفحة — ويفك ارتباط الجلسة النشطة عند تغيير الدرس."""
    old = st.session_state.get("page")
    if clear_practice and old != page and st.session_state.get("session_active"):
        reset_practice(keep_stars=True)
    st.session_state.page = page
    st.session_state.last_feedback = None


def lesson_frontier() -> int:
    """أعلى درس مفتوح: ما فتحه الوالد، أو المستوى الحالي، أو التالي إن اكتمل السابق."""
    child = db.get_child()
    unlocked = int(child.get("unlocked_through") or 1)
    current = int(child.get("current_level") or 1)
    top = max(unlocked, current, 1)
    ok, _ = progress.can_advance(current)
    if ok:
        nxt = next_level_id(current)
        if nxt:
            top = max(top, nxt)
    return top


def lesson_is_open(level_id: int) -> bool:
    return level_id <= lesson_frontier()


def star_marks(count: int) -> str:
    count = max(0, min(3, int(count)))
    return "⭐" * count + "☆" * (3 - count)


def ar_n(number: int) -> str:
    return str(number).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


def level_stars(level: dict, counts: dict[int, int]) -> int:
    if progress.can_advance(level["id"])[0]:
        return 3
    done = counts.get(level["id"], 0)
    need = max(1, int(level["success_rule"]["min_exercises"]))
    if done <= 0:
        return 0
    ratio = done / need
    if ratio >= 0.66:
        return 2
    if ratio >= 0.25:
        return 1
    return 0


def syllable_frontier() -> int:
    return max(1, int(db.get_child().get("syllable_unlocked") or 1))


def syllable_stars(lesson: dict) -> int:
    if syllable_frontier() > lesson["id"]:
        return 3
    stats = db.blend_stats(lesson["key"])
    if stats["total"] <= 0:
        return 0
    ratio = stats["correct"] / max(1, stats["total"])
    if stats["total"] >= 3 and ratio >= 0.67:
        return 3
    if ratio >= 0.34:
        return 2
    return 1


def note_syllable_unlock(ex: dict) -> None:
    parts = str(ex.get("item_key", "")).split(":")
    if len(parts) < 2 or parts[0] != "blend":
        return
    lesson = syllables.lesson_by_key(parts[1])
    if not lesson or lesson["id"] >= 9:
        return
    if syllable_frontier() != lesson["id"]:
        return
    stats = db.blend_stats(lesson["key"])
    if stats["total"] >= 3 and stats["correct"] / stats["total"] >= 0.67:
        db.update_child(syllable_unlocked=lesson["id"] + 1)


def open_lesson(level_id: int, auto_start: bool = False) -> None:
    """فتح درس مفتوح فقط. لا يُرجع مستوى الطفل إلى الوراء."""
    if not lesson_is_open(level_id):
        return
    level = get_level(level_id)
    st.session_state.level_id = level_id
    reset_practice(keep_stars=True)
    page = level.get("page", "home")
    go(page, clear_practice=False)
    if auto_start:
        weak = db.get_due_reviews(limit=3) or db.get_weak_items(limit=3)
        exs = exercises.generate_for_level(level, count=12, weak_items=weak)
        start_practice_set(exs, page)


def render_lesson_nav(current_level_id: int | None = None) -> None:
    """شريط تنقل حر: الدرس السابق / قائمة الدروس / الدرس التالي."""
    lid = current_level_id or st.session_state.level_id
    level = get_level(lid)
    prev_id = lid - 1 if lid > 1 else None
    nxt = next_level_id(lid)

    st.markdown(
        f"<div class='lesson-nav'>📚 الدرس الحالي: <b>{level.get('icon','📖')} {level['id']}. {level['name']}</b></div>",
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns([1, 1, 1])
    with c1:
        if prev_id:
            prev = get_level(prev_id)
            if st.button(
                f"➡️ السابق: {prev['name']}",
                key=f"nav_prev_{lid}",
                use_container_width=True,
            ):
                open_lesson(prev_id)
                st.rerun()
        else:
            st.button("➡️ لا يوجد سابق", key=f"nav_prev_dis_{lid}", disabled=True, use_container_width=True)
    with c2:
        if st.button("🗺️ كل الدروس", key=f"nav_map_{lid}", use_container_width=True):
            go("lessons")
            st.rerun()
    with c3:
        if nxt and lesson_is_open(nxt):
            nxt_level = get_level(nxt)
            if st.button(
                f"التالي: {nxt_level['name']} ⬅️",
                key=f"nav_next_{lid}",
                type="primary",
                use_container_width=True,
            ):
                open_lesson(nxt)
                st.rerun()
        elif nxt:
            st.button("🔒 الدرس التالي", key=f"nav_next_lock_{lid}", disabled=True, use_container_width=True)
        else:
            st.button("⬅️ نهاية المنهج", key=f"nav_next_dis_{lid}", disabled=True, use_container_width=True)


def play_sfx(name: str) -> None:
    if st.session_state.get("sound_enabled", True):
        audio.play_html_auto(name)


def companion_emoji() -> str:
    return COMPANIONS.get(st.session_state.companion, COMPANIONS["قطة"])["emoji"]


def companion_is_happy() -> bool:
    if st.session_state.page == "progress":
        return True
    fb = st.session_state.get("last_feedback") or {}
    if isinstance(fb, dict) and fb.get("is_correct"):
        return True
    if st.session_state.page == "syl_play" and st.session_state.get("syl_started"):
        queue = st.session_state.get("syl_queue") or []
        if queue and int(st.session_state.get("syl_index") or 0) >= len(queue):
            return True
    return False


def show_companion(width: int = 148, happy: bool | None = None) -> None:
    if happy is None:
        happy = companion_is_happy()
    image = illustrations.companion_image(st.session_state.companion, happy=happy)
    if image:
        st.image(str(image), width=width)
    else:
        st.markdown(
            f"<div class='companion'>{companion_emoji()}</div>",
            unsafe_allow_html=True,
        )


def show_word_art(text: str, width: int = 200) -> None:
    image = illustrations.word_image(text or "")
    if image:
        st.image(str(image), width=width)


def companion_cheer() -> str:
    return COMPANIONS.get(st.session_state.companion, COMPANIONS["قطة"])["cheer"]


# ─────────────────────────────────────────────
# الشريط الجانبي
# ─────────────────────────────────────────────

def render_sidebar() -> None:
    with st.sidebar:
        level = get_level(db.get_child().get("current_level", st.session_state.level_id))
        show_companion(width=148)
        st.markdown(
            f"""
            <div class="companion-card">
              <div style="font-size:1.45rem;font-weight:800;margin-top:0.35rem;">{st.session_state.child_name}</div>
              <div style="color:#5C6B73;font-weight:700;font-size:1.05rem;margin-top:0.3rem;">
                الدرس {level['id']}
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        nav = [
            ("home", "الرَّئِيسِيَّةُ", "home"),
            ("session", "جَلْسَةُ الْيَوْمِ", "session"),
            ("syllables", "قِسْمُ التَّقْطِيعِ", "syllables"),
            ("progress", "تَقَدُّمِي", "progress"),
            ("parent", "وَضْعُ الْوَالِدِ", "parent"),
        ]
        for key, label, page in nav:
            if st.button(label, key=f"side_{key}", use_container_width=True, type="primary" if st.session_state.page == page else "secondary"):
                go(page)
                st.rerun()


# ─────────────────────────────────────────────
# أدوات عرض مشتركة
# ─────────────────────────────────────────────

def show_goal(text: str) -> None:
    st.markdown(f"<div class='goal-chip'>🎯 الهدف: {text}</div>", unsafe_allow_html=True)


def show_display(text: str, kind: str = "word", show_legend: bool = True) -> None:
    cls = "big-letter" if kind == "letter" else ("passage-display" if kind == "passage" else "word-display")
    colored = colorize_arabic(text or "")
    st.markdown(f"<div class='{cls}'>{colored}</div>", unsafe_allow_html=True)
    if show_legend and any(ch in (text or "") for ch in "ًٌٍَُِّْ"):
        st.markdown(legend_html(), unsafe_allow_html=True)


def show_feedback(fb: dict) -> None:
    if not fb:
        return
    cls = "feedback-ok" if fb.get("is_correct") else "feedback-try"
    st.markdown(
        f"<div class='{cls}'>{fb.get('message', '')}<br/><span style='font-weight:600;font-size:1rem'>{fb.get('explain', '')}</span></div>",
        unsafe_allow_html=True,
    )


def session_timer_box() -> None:
    child = db.get_child()
    mins = child.get("session_minutes", 15)
    started = st.session_state.get("session_started_at")
    if not started:
        st.markdown(
            f"<div class='timer-box'>مدة الجلسة المقترحة: {mins} دقيقة</div>",
            unsafe_allow_html=True,
        )
        return
    elapsed = int((datetime.now() - started).total_seconds())
    remain = max(0, mins * 60 - elapsed)
    m, s = divmod(remain, 60)
    st.markdown(
        f"<div class='timer-box'>⏱️ المتبقي تقريبًا: {m:02d}:{s:02d} &nbsp;|&nbsp; نجوم الجلسة: {'⭐' * max(0, st.session_state.session_stars)}</div>",
        unsafe_allow_html=True,
    )


def _finish_blend(ex: dict, correct: bool) -> None:
    lid = ex.get("score_level", None)
    if lid is None:
        lid = 0 if st.session_state.page == "syl_play" else st.session_state.level_id
    progress.record_answer(int(lid), ex, correct, attempts=1)
    note_syllable_unlock(ex)
    if correct:
        st.session_state.correct_count = st.session_state.get("correct_count", 0) + 1
        st.session_state.session_stars = st.session_state.get("session_stars", 0) + 1
        play_sfx("success")
        st.session_state.blend_note = "أَحْسَنْتَ"
    else:
        play_sfx("soft")
        st.session_state.blend_note = "سَنُرَاجِعُهَا بِهُدُوءٍ"
    st.session_state.exercises_done = st.session_state.get("exercises_done", 0) + 1
    st.session_state.blend_ex = None
    st.session_state.blend_revealed = False
    st.session_state.blend_clap = -1
    if st.session_state.page == "syl_play":
        st.session_state.syl_index = int(st.session_state.get("syl_index") or 0) + 1
        return
    st.session_state.exercise_index += 1
    st.session_state.last_feedback = None
    if st.session_state.exercise_index >= len(st.session_state.session_exercises):
        end_session_gently()
        go("progress")


def render_blend(ex: dict) -> None:
    """المقاطع ظاهرة، ثم زر واحد يُظهر الكلمة تحتها، ثم حكم الوالد."""
    word = ex.get("word") or ex.get("display") or ""
    ex_id = str(ex.get("id"))
    note = st.session_state.pop("blend_note", None)
    if note:
        st.markdown(f"<div class='feedback-ok'>{note}</div>", unsafe_allow_html=True)
    if st.session_state.get("blend_ex") != ex_id:
        st.session_state.blend_ex = ex_id
        st.session_state.blend_revealed = False
        st.session_state.blend_clap = -1
    st.markdown('<div class="goal-chip">اِقْرَأِ الْمَقَاطِعَ</div>', unsafe_allow_html=True)
    count = max(1, len(syllables.analyze(word).syllables))
    clap = int(st.session_state.get("blend_clap") or -1)
    active = clap if 0 <= clap < count else None
    st.markdown(syllables.row_html(word, active), unsafe_allow_html=True)
    if st.session_state.get("blend_revealed"):
        show_word_art(word, width=160)
        st.markdown(syllables.word_html(word), unsafe_allow_html=True)
        if st.button("قَرَأَهَا صَحَّ", key=f"blend_ok_{ex_id}", type="primary", use_container_width=True):
            _finish_blend(ex, True)
            st.rerun()
        if st.button("يَحْتَاجُ مُسَاعَدَةً", key=f"blend_help_{ex_id}", use_container_width=True):
            _finish_blend(ex, False)
            st.rerun()
        return
    if st.button("صَفِّقْ", key=f"blend_clap_{ex_id}", type="tertiary", use_container_width=True):
        st.session_state.blend_clap = (clap + 1) % count
        play_sfx("click")
        st.rerun()
    if active is not None:
        st.markdown(
            f"<p class='lead' style='text-align:center'>مَقْطَعٌ {ar_n(active + 1)} مِنْ {ar_n(count)}</p>",
            unsafe_allow_html=True,
        )
    if st.button("أَظْهِرِ الْكَلِمَةَ", key=f"blend_show_{ex_id}", type="primary", use_container_width=True):
        st.session_state.blend_revealed = True
        st.rerun()


def render_exercise_card(ex: dict, key_prefix: str, level_id: int | None = None) -> None:
    """يعرض تمرينًا واحدًا مع تغذية راجعة فورية."""
    if ex.get("type") == "syllable_blend":
        render_blend(ex)
        return
    show_goal(ex.get("prompt", ""))
    if ex.get("type") in ("word_meaning", "read_aloud_prompt"):
        show_word_art(ex.get("word") or ex.get("display") or "")
    kind = "letter" if ex.get("type") in ("visual_spot", "haraka_identify") else (
        "passage" if "passage" in ex.get("type", "") or ex.get("type") == "sentence_read" else "word"
    )
    if ex.get("type") in ("passage_read", "passage_comprehension", "repeated_reading", "sentence_read"):
        kind = "passage"
    show_display(ex.get("display", ""), kind=kind)

    if ex.get("tip"):
        st.caption(f"💡 {ex['tip']}")

    fb = st.session_state.get("last_feedback")
    if fb and fb.get("ex_id") == ex.get("id"):
        show_feedback(fb)
        cols = st.columns(2)
        with cols[0]:
            if fb.get("show_retry"):
                if st.button("لنجرب مرة أخرى", key=f"{key_prefix}_retry", use_container_width=True):
                    st.session_state.last_feedback = None
                    st.session_state.attempts = st.session_state.get("attempts", 1) + 1
                    st.rerun()
            else:
                if st.button("التالي ⬅️", key=f"{key_prefix}_next", type="primary", use_container_width=True):
                    advance_after_correct(ex)
                    st.rerun()
        with cols[1]:
            if fb.get("is_correct"):
                show_companion(width=120, happy=True)
                st.caption(companion_cheer())
        return

    options = ex.get("options") or []
    if not options:
        st.info("لا خيارات لهذا التمرين.")
        return

    # زر واحد لكل خيار — خط كبير جدًا عبر CSS
    for i, opt in enumerate(options):
        if st.button(str(opt), key=f"{key_prefix}_opt_{i}", use_container_width=True):
            result = exercises.check_answer(ex, opt)
            lid = ex.get("score_level", level_id or st.session_state.level_id)
            progress.record_answer(
                int(lid), ex, result["is_correct"], attempts=st.session_state.get("attempts", 1)
            )
            if result["is_correct"]:
                st.session_state.correct_count += 1
                st.session_state.session_stars += 1
                play_sfx("success" if st.session_state.attempts == 1 else "encourage")
            else:
                play_sfx("soft")
            st.session_state.exercises_done += 1
            st.session_state.last_feedback = {**result, "ex_id": ex.get("id")}
            if not result["is_correct"] and not result.get("soft_help"):
                st.session_state.last_feedback["explain"] += " اقرأ الإجابة الصحيحة بصوت عالٍ مع ولي الأمر."
            st.rerun()

    # تنقل داخل التمارين: سابق / تخطي
    st.markdown("---")
    n1, n2, n3 = st.columns(3)
    with n1:
        if st.button("➡️ تمرين سابق", key=f"{key_prefix}_prev_ex", use_container_width=True):
            if st.session_state.exercise_index > 0:
                st.session_state.exercise_index -= 1
                st.session_state.last_feedback = None
                st.session_state.attempts = 1
            st.rerun()
    with n2:
        if st.button("⏭️ تخطي", key=f"{key_prefix}_skip_ex", use_container_width=True):
            st.session_state.last_feedback = None
            st.session_state.attempts = 1
            st.session_state.exercise_index += 1
            if st.session_state.exercise_index >= len(st.session_state.session_exercises):
                end_session_gently()
                go("progress")
            st.rerun()
    with n3:
        if st.button("🗺️ درس آخر", key=f"{key_prefix}_other_lesson", use_container_width=True):
            reset_practice(keep_stars=True)
            go("lessons")
            st.rerun()


def advance_after_correct(ex: dict) -> None:
    st.session_state.last_feedback = None
    st.session_state.attempts = 1
    # داخل الجلسة
    if st.session_state.session_active and st.session_state.session_exercises:
        st.session_state.exercise_index += 1
        # مكافأة كل 6 تمارين
        if st.session_state.exercises_done and st.session_state.exercises_done % 6 == 0:
            play_sfx("star")
        if st.session_state.exercise_index >= len(st.session_state.session_exercises):
            end_session_gently()
            go("progress")
    elif st.session_state.page == "assessment":
        st.session_state.assessment_index += 1


def end_session_gently() -> None:
    result = progress.finish_session(
        {
            "session_started_at": st.session_state.session_started_at,
            "exercises_done": st.session_state.exercises_done,
            "correct_count": st.session_state.correct_count,
            "session_stars": st.session_state.session_stars,
            "tired": st.session_state.tired,
            "session_db_id": st.session_state.session_db_id,
        }
    )
    st.session_state.session_active = False
    st.session_state.last_session_result = result
    play_sfx("finish")


def start_practice_set(ex_list: list[dict], page: str) -> None:
    st.session_state.session_active = True
    st.session_state.session_started_at = datetime.now()
    st.session_state.session_db_id = db.start_session_log()
    st.session_state.session_exercises = ex_list
    st.session_state.exercise_index = 0
    st.session_state.exercises_done = 0
    st.session_state.correct_count = 0
    st.session_state.session_stars = 0
    st.session_state.attempts = 1
    st.session_state.tired = False
    st.session_state.last_feedback = None
    go(page)


# ─────────────────────────────────────────────
# الشاشات
# ─────────────────────────────────────────────

def page_home() -> None:
    child = db.get_child()
    level = get_level(child.get("current_level", 1))
    syl = syllables.lesson_by_id(min(syllable_frontier(), 9))
    with st.container(border=True):
        show_companion(width=160, happy=False)
        st.markdown(
            f"""
            <div class="page-title">مَرْحَبًا {st.session_state.child_name}</div>
            <p class="lead">دَرْسُ الْيَوْمِ: {level['name']}</p>
            <div class="star-line">{star_marks(level_stars(level, db.count_results_by_level()))}</div>
            """,
            unsafe_allow_html=True,
        )
        if not child.get("assessment_done"):
            if st.button("اِبْدَأِ التَّعَارُفَ", type="primary", use_container_width=True):
                go("assessment")
                st.rerun()
        elif st.button("اِبْدَأْ", type="primary", use_container_width=True):
            st.session_state.level_id = level["id"]
            go("session")
            st.rerun()
    with st.container(border=True):
        st.markdown(
            f"""
            <div class="map-title">قِسْمُ التَّقْطِيعِ</div>
            <p class="lead">{syl['name']}</p>
            <div class="star-line">{star_marks(syllable_stars(syl))}</div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("اِبْدَأِ التَّقْطِيعَ", type="primary", use_container_width=True):
            go("syllables")
            st.rerun()
    if st.button("خَرِيطَةُ الدُّرُوسِ", type="tertiary", use_container_width=True):
        go("lessons")
        st.rerun()


def page_lessons() -> None:
    st.markdown('<div class="page-title">خَرِيطَةُ الدُّرُوسِ</div>', unsafe_allow_html=True)
    current = db.get_child().get("current_level", 1)
    counts = db.count_results_by_level()
    for lvl in LEVELS:
        opened = lesson_is_open(lvl["id"])
        stars = level_stars(lvl, counts)
        ratio = 100 if stars == 3 else int(stars / 3 * 100)
        marker = "is-current" if lvl["id"] == current else ("is-locked" if not opened else "")
        with st.container(border=True):
            st.markdown(
                f"<div class='{marker}'><div class='map-title'>الدرس {lvl['id']}: {lvl['name']}</div>"
                f"<span class='map-sub'>{lvl['goal']}</span>"
                f"<div class='star-line'>{star_marks(stars)}</div>"
                f"<div class='bar'><div class='bar-fill' style='width:{ratio}%'></div></div></div>",
                unsafe_allow_html=True,
            )
            if opened:
                if st.button("اِبْدَأْ", key=f"map_open_{lvl['id']}", type="primary", use_container_width=True):
                    open_lesson(lvl["id"])
                    st.rerun()
            else:
                st.markdown('<div class="lock-note">🔒 يُفْتَحُ بَعْدَ الدَّرْسِ السَّابِقِ</div>', unsafe_allow_html=True)


def page_assessment() -> None:
    st.markdown("<div class='section-title'>🔎 التقييم الأولي</div>", unsafe_allow_html=True)
    show_goal("نتعرّف على نقط قوتك لنختار أفضل بداية")

    if not st.session_state.assessment_items:
        st.info("اختبار قصير ولطيف — بدون رسائل سلبية. يمكنك التوقف في أي وقت.")
        if st.button("اِبْدَأِ التَّقْيِيمَ", type="primary", use_container_width=True):
            st.session_state.assessment_items = exercises.generate_assessment()
            st.session_state.assessment_index = 0
            st.session_state.assessment_scores = {
                "similar": [],
                "harakat": [],
                "madd": [],
                "words": [],
                "sentences": [],
            }
            st.session_state.assessment_answers = []
            st.session_state.last_feedback = None
            play_sfx("click")
            st.rerun()
        return

    items = st.session_state.assessment_items
    idx = st.session_state.assessment_index

    if idx >= len(items):
        # احسب النتائج
        scores = {}
        for section, vals in st.session_state.assessment_scores.items():
            scores[section] = (sum(vals) / len(vals)) if vals else 0.0
        suggested = suggest_level_from_assessment(scores)
        db.save_assessment(scores, suggested)
        st.session_state.level_id = suggested
        play_sfx("finish")
        st.markdown("<div class='feedback-ok'>انتهى التقييم بنجاح!</div>", unsafe_allow_html=True)
        st.write("نتائجك التقريبية:")
        labels = {
            "similar": "الحروف المتشابهة",
            "harakat": "الحركات",
            "madd": "المدود",
            "words": "الكلمات",
            "sentences": "الجمل",
        }
        for k, v in scores.items():
            st.progress(v, text=f"{labels.get(k, k)}: {int(v * 100)}%")
        st.success(f"نقترح البدء من المستوى: {get_level(suggested)['name']}")
        if st.button("اِبْدَأْ مِنْ هَذَا الْمُسْتَوَى", type="primary", use_container_width=True):
            st.session_state.assessment_items = []
            go("session")
            st.rerun()
        return

    ex = items[idx]
    st.caption(f"قسم: {ex.get('section_title', '')} — سؤال {idx + 1} من {len(items)}")
    st.progress((idx) / len(items))

    # مكافأة خفيفة كل 6 أسئلة
    if idx > 0 and idx % 6 == 0 and not st.session_state.last_feedback:
        st.markdown("<div class='feedback-ok'>🌟 استراحة نجمة! أنت تقوم بعمل رائع</div>", unsafe_allow_html=True)

    show_goal(ex.get("prompt", ""))
    kind = "letter" if ex["type"] in ("visual_spot", "haraka_identify") else "word"
    if "sentence" in ex["type"] or "passage" in ex["type"]:
        kind = "passage"
    show_display(ex.get("display", ""), kind=kind)

    fb = st.session_state.last_feedback
    if fb and fb.get("ex_id") == ex.get("id"):
        show_feedback(fb)
        if st.button("التالي", type="primary", use_container_width=True):
            section = ex.get("section", "similar")
            st.session_state.assessment_scores.setdefault(section, []).append(
                1 if fb.get("is_correct") else 0
            )
            st.session_state.assessment_index += 1
            st.session_state.last_feedback = None
            st.session_state.attempts = 1
            st.rerun()
        return

    for i, opt in enumerate(ex.get("options", [])):
        if st.button(str(opt), key=f"as_opt_{idx}_{i}", use_container_width=True):
            result = exercises.check_answer(ex, opt)
            play_sfx("success" if result["is_correct"] else "soft")
            st.session_state.last_feedback = {**result, "ex_id": ex["id"]}
            st.rerun()


def page_session() -> None:
    if not st.session_state.session_active:
        st.session_state.level_id = db.get_child().get("current_level", 1)
    level = get_level(st.session_state.level_id)
    if not st.session_state.session_active:
        due = db.get_due_reviews(limit=5)
        with st.container(border=True):
            st.markdown(
                f"<div class='page-title'>جَلْسَةُ الْيَوْمِ</div><p class='lead'>{level['name']}</p>"
                f"<p class='lead'>{level['goal']}</p>",
                unsafe_allow_html=True,
            )
            session_timer_box()
            if due:
                st.markdown(
                    f"<p class='lead'>سَنُرَاجِعُ {ar_n(len(due))} كَلِمَاتٍ بِهُدُوءٍ دَاخِلَ الْجَلْسَةِ.</p>",
                    unsafe_allow_html=True,
                )
            if st.button("اِبْدَأْ", type="primary", use_container_width=True):
                weak = db.get_due_reviews(limit=5) or db.get_weak_items(limit=5)
                exs = exercises.generate_for_level(level, count=12, weak_items=weak)
                if level.get("key") != "words_syllables":
                    spot = min(3, len(exs))
                    for offset, blend in enumerate(exercises.make_session_blends(2)):
                        exs.insert(spot + offset, blend)
                if not any(e.get("type") == "repeated_reading" for e in exs):
                    exs.append(exercises.make_repeated_reading())
                start_practice_set(exs, "session")
                play_sfx("star")
                st.rerun()
        if st.button("خَرِيطَةُ الدُّرُوسِ", type="tertiary"):
            go("lessons")
            st.rerun()
        return

    # أثناء الجلسة
    idx = st.session_state.exercise_index
    exs = st.session_state.session_exercises
    if idx >= len(exs):
        end_session_gently()
        go("progress")
        st.rerun()
        return

    ex = exs[idx]
    session_timer_box()
    st.markdown(
        f"<p class='lead'>تَمْرِينٌ {ar_n(idx + 1)} مِنْ {ar_n(len(exs))}</p>",
        unsafe_allow_html=True,
    )
    st.progress(idx / max(1, len(exs)))

    if ex.get("type") == "repeated_reading":
        render_repeated_inline(ex)
        return

    render_exercise_card(ex, key_prefix=f"sess_{idx}", level_id=level["id"])

    st.markdown("---")
    if st.button("أَنَا تَعِبْتُ", use_container_width=True):
        st.session_state.tired = True
        end_session_gently()
        go("progress")
        st.rerun()


def render_repeated_inline(ex: dict) -> None:
    """قراءة متكررة داخل الجلسة أو الشاشة المستقلة."""
    passage = ex.get("passage") or TEXTS["passages"][0]
    if st.session_state.rr_passage is None:
        st.session_state.rr_passage = passage
        st.session_state.rr_round = 1
        st.session_state.rr_results = []
        st.session_state.rr_start = None

    p = st.session_state.rr_passage
    round_n = st.session_state.rr_round
    show_goal(f"قراءة متكررة — الجولة {round_n} من 3")
    tips = {
        1: "اقرأ بهدوء ودقة",
        2: "اقرأ أوضح قليلًا",
        3: "اقرأ بطلاقة لطيفة (بدون تسرع)",
    }
    st.caption(tips.get(round_n, ""))
    show_display(p["text"], kind="passage")

    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("اِبْدَأِ التَّوْقِيتَ", key=f"rr_start_{round_n}", use_container_width=True):
            st.session_state.rr_start = time.time()
            play_sfx("click")
            st.rerun()
    with c2:
        total_words = p.get("word_count", 40)
        correct = st.number_input(
            "كلمات صحيحة (تقريب ولي الأمر)",
            min_value=0,
            max_value=total_words,
            value=total_words,
            key=f"rr_correct_{round_n}",
        )
    with c3:
        st.write("")
        st.write("")
        if st.button("أَنْهَيْتُ هَذِهِ الْجَوْلَةَ", key=f"rr_done_{round_n}", type="primary", use_container_width=True):
            started = st.session_state.rr_start or time.time()
            seconds = max(1.0, time.time() - started)
            db.save_repeated_reading(p["id"], round_n, int(correct), total_words, seconds)
            st.session_state.rr_results.append(
                {"round": round_n, "correct": int(correct), "total": total_words, "seconds": seconds}
            )
            st.session_state.session_stars += 1
            play_sfx("encourage")
            if round_n >= 3:
                # انتهى
                st.session_state.rr_passage = None
                st.session_state.last_feedback = {
                    "is_correct": True,
                    "message": "ثلاث قراءات رائعة!",
                    "explain": "انظر رسم التقدم أدناه — أنت تتحسن.",
                    "ex_id": ex.get("id"),
                    "show_retry": False,
                }
                progress.record_answer(st.session_state.level_id, ex, True)
                st.session_state.exercise_index += 1
                st.session_state.exercises_done += 1
                st.session_state.rr_round = 1
                st.session_state.rr_results = []
                st.rerun()
            else:
                st.session_state.rr_round += 1
                st.session_state.rr_start = None
                st.rerun()

    if st.session_state.rr_results:
        df = pd.DataFrame(st.session_state.rr_results)
        df["دقة %"] = (df["correct"] / df["total"] * 100).round(0)
        st.bar_chart(df.set_index("round")[["دقة %"]])
        st.caption("لا توجد درجات سلبية — فقط تقدم ملحوظ 🌟")


def _lesson_landing(level_id: int) -> None:
    """شاشة درس: شرح قصير ثم زر واحد يبدأ التمارين."""
    level = get_level(level_id)
    if not lesson_is_open(level_id):
        st.markdown(
            f"<div class='page-title'>{level['name']}</div><div class='lock-note'>🔒 يُفْتَحُ بَعْدَ الدَّرْسِ السَّابِقِ</div>",
            unsafe_allow_html=True,
        )
        if st.button("خَرِيطَةُ الدُّرُوسِ", type="tertiary"):
            go("lessons")
            st.rerun()
        return
    st.session_state.level_id = level_id
    active_here = (
        st.session_state.session_active
        and st.session_state.page == level.get("page")
        and st.session_state.session_exercises
    )
    if active_here:
        _run_active_practice()
        return
    if st.session_state.session_active:
        reset_practice(keep_stars=True)
    with st.container(border=True):
        st.markdown(
            f"<div class='page-title'>{level['name']}</div><p class='lead'>{level['child_explain']}</p>",
            unsafe_allow_html=True,
        )
        if st.button("اِبْدَأْ", type="primary", use_container_width=True, key=f"start_lvl_{level_id}"):
            weak = db.get_due_reviews(limit=3) or db.get_weak_items(limit=3)
            exs = exercises.generate_for_level(level, count=12, weak_items=weak)
            start_practice_set(exs, level["page"])
            play_sfx("star")
            st.rerun()
    if st.button("خَرِيطَةُ الدُّرُوسِ", type="tertiary", key=f"map_from_{level_id}"):
        go("lessons")
        st.rerun()


def page_letters() -> None:
    _lesson_landing(1)


def page_harakat() -> None:
    _lesson_landing(2)


def page_madd() -> None:
    _lesson_landing(3)


def page_sukun() -> None:
    _lesson_landing(4)


def page_words() -> None:
    _lesson_landing(5)


def page_texts() -> None:
    _lesson_landing(6)


def page_fluency() -> None:
    _lesson_landing(7)


def page_passages() -> None:
    _lesson_landing(8)


def page_review() -> None:
    _lesson_landing(9)


def page_repeated() -> None:
    st.markdown("<div class='section-title'>🔁 قراءة متكررة</div>", unsafe_allow_html=True)
    show_goal("أقرأ النص 3 مرات وأتابع تحسّني")
    titles = {p["id"]: p["title"] for p in TEXTS["passages"]}
    pid = st.selectbox("اختر نصًا", options=list(titles.keys()), format_func=lambda i: titles[i])
    passage = next(p for p in TEXTS["passages"] if p["id"] == pid)

    if st.button("اِبْدَأِ الْقِرَاءَةَ الْمُتَكَرِّرَةَ", type="primary", use_container_width=True):
        ex = exercises.make_repeated_reading(passage)
        st.session_state.rr_passage = None
        start_practice_set([ex], "repeated")
        st.rerun()
        return

    if st.session_state.session_active and st.session_state.session_exercises:
        ex = st.session_state.session_exercises[min(st.session_state.exercise_index, len(st.session_state.session_exercises) - 1)]
        if ex.get("type") == "repeated_reading":
            render_repeated_inline(ex)
            return

    stats = db.get_repeated_reading_stats(pid)
    if stats:
        df = pd.DataFrame(stats)
        df["دقة %"] = (df["correct_words"] / df["total_words"] * 100).round(0)
        st.subheader("آخر محاولاتك")
        st.bar_chart(df.head(6).set_index("round_number")[["دقة %"]])


def _run_active_practice() -> None:
    if not st.session_state.session_active:
        return
    idx = st.session_state.exercise_index
    exs = st.session_state.session_exercises
    if idx >= len(exs):
        end_session_gently()
        st.success("اِنْتَهَتِ الْمَجْمُوعَةُ! أَحْسَنْتَ")
        # بعد إنهاء الدرس: اقترح الانتقال للتالي أو خريطة الدروس
        nxt = next_level_id(st.session_state.level_id)
        c1, c2 = st.columns(2)
        with c1:
            if nxt and st.button("الدرس التالي ⬅️", type="primary", use_container_width=True):
                open_lesson(nxt)
                st.rerun()
        with c2:
            if st.button("🗺️ كل الدروس", use_container_width=True):
                go("lessons")
                st.rerun()
        return
    ex = exs[idx]
    session_timer_box()
    st.caption(f"تمرين {idx + 1} / {len(exs)}")
    st.progress(idx / max(1, len(exs)))
    if ex.get("type") == "repeated_reading":
        render_repeated_inline(ex)
    else:
        render_exercise_card(ex, key_prefix=f"prac_{st.session_state.page}_{idx}")
    if st.button("أَنَا تَعِبْتُ", key=f"tired_{st.session_state.page}"):
        st.session_state.tired = True
        end_session_gently()
        go("progress")
        st.rerun()


def page_progress_dash() -> None:
    st.markdown('<div class="section-title">🌟 لوحة تقدمي</div>', unsafe_allow_html=True)
    dash = progress.dashboard()
    child = dash["child"]
    level = dash["level"]

    with st.container(border=True):
        show_companion(width=160, happy=True)
        st.markdown(
            f"""
            <div style="text-align:center;font-size:1.3rem;font-weight:900;">{child.get('name','سامي')} — بَطَلُ الْقِرَاءَةِ</div>
            <div style="text-align:center;margin-top:0.35rem;font-weight:700;color:#6a7f88;">
              الدرس {level['id']}: {level['name']}
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ملخص آخر جلسة
    last = st.session_state.get("last_session_result")
    if last:
        s = last["summary"]
        st.markdown(
            f"<div class='feedback-ok'>{companion_emoji()} أَحْسَنْتَ الْيَوْمَ! "
            f"تَمَارِينُ: {ar_n(s['exercises_done'])} — إِجَابَاتٌ صَحِيحَةٌ: {ar_n(s['correct_count'])} — "
            f"نُجُومٌ: {ar_n(s['stars'])} — وَقْتٌ: {ar_n(s['duration_seconds'] // 60)} د</div>",
            unsafe_allow_html=True,
        )
        if last.get("advance", {}).get("advanced"):
            st.balloons()
            play_sfx("finish")
            st.success(last["advance"]["message"])
            if last["advance"].get("badge"):
                st.markdown(f"<span class='badge-pill'>🏅 {last['advance']['badge']}</span>", unsafe_allow_html=True)
        elif last.get("advance", {}).get("message"):
            st.info(last["advance"]["message"])
        st.session_state.last_session_result = None

    c1, c2, c3 = st.columns(3)
    c1.metric("المستوى", f"{level['id']} — {level['name']}")
    c2.metric("الدقة الحالية", f"{int(dash['accuracy'] * 100)}%")
    today = dash["weekly_stars"][-1]["stars"] if dash["weekly_stars"] else 0
    c3.metric("نجوم اليوم", today)

    st.markdown("#### النجوم هذا الأسبوع")
    week_df = pd.DataFrame(dash["weekly_stars"])
    week_df["اليوم"] = week_df["day"].str[5:]  # MM-DD
    st.bar_chart(week_df.set_index("اليوم")[["stars"]])
    st.markdown(
        f"<div class='star-row'>{'⭐' * min(20, today)}{'☆' * max(0, 5 - min(5, today))}</div>",
        unsafe_allow_html=True,
    )

    st.markdown("#### شاراتي")
    if dash["badges"]:
        cols = st.columns(min(3, len(dash["badges"])))
        for i, badge in enumerate(dash["badges"]):
            with cols[i % len(cols)]:
                image = illustrations.badge_image(badge.get("badge_key", ""))
                if image:
                    st.image(str(image), width=120)
                st.markdown(
                    f"<div class='badge-pill'>{badge['badge_name']}</div>",
                    unsafe_allow_html=True,
                )
    else:
        st.caption("لم تُجمع شارات بعد — كل مستوى يمنحك شارة عند الإتقان.")

    st.markdown("#### نُرَاجِعُ بِهُدُوءٍ")
    weak = dash["weak_items"]
    if weak:
        for w in weak[:10]:
            status = "✅ تحسّن" if w.get("resolved") else f"مراجعة: {w.get('next_review')}"
            st.markdown(
                f"<div class='plan-box'>{w['item_type']} — <b>{w['item_key']}</b> "
                f"(أخطاء: {w['times_wrong']}) — {status}</div>",
                unsafe_allow_html=True,
            )
    else:
        st.success("لا عناصر ضعيفة الآن — ممتاز!")

    st.markdown("#### معيار الانتقال")
    st.info(dash["gate_message"])
    c1, c2 = st.columns(2)
    with c1:
        if dash["can_advance"]:
            if st.button("الانتقال للمستوى التالي (بعد الإتقان)", type="primary", use_container_width=True):
                res = progress.try_advance()
                st.session_state.level_id = db.get_child()["current_level"]
                play_sfx("finish")
                st.success(res["message"])
                st.rerun()
        else:
            nxt = next_level_id(level["id"])
            if nxt and lesson_is_open(nxt) and st.button("الدَّرْسُ التَّالِي", use_container_width=True):
                open_lesson(nxt)
                st.rerun()
    with c2:
        if st.button("🗺️ اختيار أي درس", use_container_width=True):
            go("lessons")
            st.rerun()


def page_parent() -> None:
    st.markdown("<div class='section-title'>وَضْعُ الْوَالِدِ</div>", unsafe_allow_html=True)
    st.caption("هَذِهِ الشَّاشَةُ لِلْكِبَارِ فَقَطْ.")

    if not st.session_state.parent_pin_ok:
        pin = st.text_input("رمز بسيط للدخول (افتراضي: 1234)", type="password")
        if st.button("دخول"):
            if pin == "1234":
                st.session_state.parent_pin_ok = True
                play_sfx("click")
                st.rerun()
            else:
                st.warning("الرمز غير صحيح")
        st.info("يمكنك تغيير الرمز لاحقًا من الكود إن رغبت.")
        return

    if "sound_toggle" not in st.session_state:
        st.session_state.sound_toggle = bool(st.session_state.get("sound_enabled", True))

    def _save_sound() -> None:
        st.session_state.sound_enabled = bool(st.session_state.sound_toggle)
        db.update_child(sound_on=1 if st.session_state.sound_enabled else 0)

    st.toggle("نَغَمَاتُ النَّجَاحِ", key="sound_toggle", on_change=_save_sound)

    tabs = st.tabs(["التقرير", "المستوى والجلسة", "إضافة محتوى", "بطاقات ورقية", "الأخطاء الشائعة"])

    with tabs[0]:
        report = db.get_error_report()
        dash = progress.dashboard()
        st.write(f"الطفل: **{dash['child']['name']}** — المستوى: **{dash['level']['name']}**")
        st.metric("دقة حديثة", f"{int(dash['accuracy'] * 100)}%")
        if report:
            st.dataframe(pd.DataFrame(report), use_container_width=True)
        else:
            st.success("لا أخطاء مسجّلة بعد.")
        due = dash["due_reviews"]
        st.subheader("مراجعات مستحقة")
        if due:
            st.dataframe(pd.DataFrame(due)[["item_type", "item_key", "next_review", "times_wrong"]], use_container_width=True)
        else:
            st.caption("لا مراجعات مستحقة اليوم.")

    with tabs[1]:
        child = db.get_child()
        name = st.text_input("اسم الطفل", value=child.get("name", "سامي"))
        if "parent_companion_select" not in st.session_state:
            st.session_state.parent_companion_select = (
                child.get("companion", "قطة") if child.get("companion", "قطة") in COMPANIONS else "قطة"
            )
        art_choices = [("قطة", "قِطَّةٌ"), ("نجم", "نَجْمٌ"), ("بطل", "بَطَلٌ")]
        art_cols = st.columns(3)
        for col, (key, label) in zip(art_cols, art_choices):
            with col:
                picture = illustrations.companion_image(key, happy=False)
                if picture:
                    st.image(str(picture), width=110)
                if st.button(label, key=f"pick_companion_{key}", use_container_width=True):
                    st.session_state.parent_companion_select = key
                    st.rerun()
        companion = st.selectbox(
            "الشخصية المرافقة",
            list(COMPANIONS.keys()),
            key="parent_companion_select",
        )
        level_id = st.selectbox(
            "درس اليوم",
            options=[l["id"] for l in LEVELS],
            format_func=lambda i: f"{i}. {get_level(i)['name']}",
            index=max(0, int(child.get("current_level", 1)) - 1),
        )
        read_until = st.selectbox(
            "فتح دروس القراءة حتى",
            options=[l["id"] for l in LEVELS],
            format_func=lambda i: f"{i}. {get_level(i)['name']}",
            index=max(0, min(len(LEVELS), lesson_frontier()) - 1),
        )
        syl_cap = min(9, syllable_frontier())
        syl_until = st.selectbox(
            "فتح دروس التقطيع حتى",
            options=list(range(1, 10)),
            format_func=lambda i: f"{i}. {syllables.lesson_by_id(i)['name']}",
            index=syl_cap - 1,
        )
        minutes = st.slider("مدة الجلسة اليومية (دقائق)", 10, 25, int(child.get("session_minutes", 15)))
        if st.button("حفظ إعدادات الوالد", type="primary"):
            db.update_child(
                name=name.strip() or "سامي",
                companion=companion,
                current_level=int(level_id),
                session_minutes=int(minutes),
                unlocked_through=max(int(read_until), int(level_id)),
                syllable_unlocked=int(syl_until),
            )
            st.session_state.child_name = name.strip() or "سامي"
            st.session_state.companion = companion
            st.session_state.level_id = int(level_id)
            st.success("تم الحفظ")
        st.markdown("---")
        if st.button("إعادة التقييم الأولي"):
            db.update_child(assessment_done=0, assessment_result=None)
            st.session_state.assessment_items = []
            st.success("جاهز لإعادة التقييم من قائمة التقييم")

    with tabs[2]:
        ctype = st.selectbox("نوع المحتوى", ["word", "sentence", "passage"])
        title = st.text_input("عنوان (اختياري)")
        body = st.text_area("النص مشكّلًا قدر الإمكان", height=120)
        lvl = st.number_input("مستوى مقترح", 1, 9, 5)
        if st.button("إضافة"):
            if body.strip():
                db.add_parent_content(ctype, body.strip(), title=title, level_id=int(lvl))
                st.success("أُضيف المحتوى — سيظهر في قائمة المحتوى المضاف")
                play_sfx("success")
            else:
                st.warning("اكتب محتوى أولًا")
        added = db.list_parent_content()
        if added:
            st.subheader("محتوى مضاف")
            for a in added[:20]:
                st.markdown(
                    f"<div class='plan-box'><b>{a['content_type']}</b> — {a.get('title') or ''} "
                    f"<br/>{a['body']}</div>",
                    unsafe_allow_html=True,
                )

    with tabs[3]:
        st.write("بطاقات تدريب للطباعة (افتح طباعة المتصفح Ctrl/Cmd+P)")
        cards = exercises.build_printable_cards(16)
        for card in cards:
            with st.container(border=True):
                picture = illustrations.word_image(card["front"])
                if picture:
                    st.image(str(picture), width=160)
                st.markdown(
                    f"<div style='font-size:2rem;font-weight:800'>{card['front']}</div>"
                    f"<div style='color:#5C6B73;margin-top:0.4rem'>{card['category']}</div>"
                    f"<div style='margin-top:0.6rem'>{card['back']}</div>",
                    unsafe_allow_html=True,
                )

    with tabs[4]:
        st.write("كلمات شائعة الخطأ — للمراجعة المنزلية")
        for e in WORDS.get("common_errors", []):
            st.markdown(
                f"<div class='plan-box'><b>{e['word']}</b> — يُخلط مع «{e['confused_with']}» "
                f"({e['type']} / {e['pair']})</div>",
                unsafe_allow_html=True,
            )


def page_syllables() -> None:
    st.markdown('<div class="page-title">قِسْمُ التَّقْطِيعِ</div>', unsafe_allow_html=True)
    opened = syllable_frontier()
    for lesson in syllables.LESSONS:
        is_open = lesson["id"] <= opened
        stars = syllable_stars(lesson)
        marker = "is-current" if lesson["id"] == min(opened, 9) else ("" if is_open else "is-locked")
        with st.container(border=True):
            st.markdown(
                f"<div class='{marker}'><div class='map-title'>{lesson['id']}. {lesson['name']}</div>"
                f"<span class='map-sub'>{lesson['explain']}</span>"
                f"<div class='star-line'>{star_marks(stars)}</div></div>",
                unsafe_allow_html=True,
            )
            if is_open:
                if st.button("اِبْدَأْ", key=f"syl_open_{lesson['id']}", type="primary", use_container_width=True):
                    _begin_syllable_lesson(lesson["id"])
                    st.rerun()
            else:
                st.markdown('<div class="lock-note">🔒 يُفْتَحُ بَعْدَ الدَّرْسِ السَّابِقِ</div>', unsafe_allow_html=True)


def _begin_syllable_lesson(lesson_id: int) -> None:
    lesson = syllables.lesson_by_id(lesson_id)
    words = list(lesson["words"])
    random.shuffle(words)
    st.session_state.syl_lesson_id = lesson_id
    st.session_state.syl_queue = words
    st.session_state.syl_index = 0
    st.session_state.syl_started = False
    st.session_state.blend_ex = None
    go("syl_play", clear_practice=False)


def page_syl_play() -> None:
    lesson = syllables.lesson_by_id(int(st.session_state.get("syl_lesson_id") or 1))
    if lesson["id"] > syllable_frontier():
        go("syllables")
        st.rerun()
        return
    if not st.session_state.get("syl_started"):
        with st.container(border=True):
            st.markdown(
                f"<div class='page-title'>{lesson['name']}</div><p class='lead'>{lesson['explain']}</p>",
                unsafe_allow_html=True,
            )
            for word in lesson["words"][:2]:
                st.markdown(syllables.row_html(word), unsafe_allow_html=True)
            if st.button("اِبْدَأْ", type="primary", use_container_width=True, key="syl_begin"):
                st.session_state.syl_started = True
                st.rerun()
        if st.button("رُجُوعٌ", type="tertiary", key="syl_back_intro"):
            go("syllables")
            st.rerun()
        return
    queue = list(st.session_state.get("syl_queue") or lesson["words"])
    idx = int(st.session_state.get("syl_index") or 0)
    if idx >= len(queue):
        with st.container(border=True):
            st.markdown(
                f"<div class='page-title'>أَنْهَيْتُ الدَّرْسَ</div>"
                f"<div class='star-line'>{star_marks(syllable_stars(lesson))}</div>",
                unsafe_allow_html=True,
            )
            nxt = lesson["id"] + 1
            if nxt <= 9 and syllable_frontier() >= nxt:
                if st.button("الدَّرْسُ التَّالِي", type="primary", use_container_width=True):
                    _begin_syllable_lesson(nxt)
                    st.rerun()
        if st.button("رُجُوعٌ", type="tertiary", key="syl_back_done"):
            go("syllables")
            st.rerun()
        return
    word = queue[idx]
    ex = exercises.make_syllable_blend(word=word, lesson_key=lesson["key"])
    ex["id"] = f"syl_{lesson['id']}_{idx}_{word}"
    ex["score_level"] = 0
    st.markdown(
        f"<p class='lead'>كَلِمَةٌ {ar_n(idx + 1)} مِنْ {ar_n(len(queue))}</p>",
        unsafe_allow_html=True,
    )
    render_blend(ex)


# ─────────────────────────────────────────────
# التشغيل
# ─────────────────────────────────────────────

def main() -> None:
    init_state()
    render_sidebar()

    page = st.session_state.page
    routes = {
        "home": page_home,
        "lessons": page_lessons,
        "assessment": page_assessment,
        "session": page_session,
        "letters": page_letters,
        "harakat": page_harakat,
        "madd": page_madd,
        "sukun": page_sukun,
        "words": page_words,
        "texts": page_texts,
        "fluency": page_fluency,
        "passages": page_passages,
        "review": page_review,
        "repeated": page_repeated,
        "progress": page_progress_dash,
        "parent": page_parent,
        "syllables": page_syllables,
        "syl_play": page_syl_play,
    }
    routes.get(page, page_home)()


if __name__ == "__main__":
    main()
