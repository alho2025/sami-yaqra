"""
سامي يقرأ — تطبيق تفاعلي لتعليم القراءة العربية للأطفال
مخصص للكمبيوتر (سطح المكتب) عبر Streamlit محليًا.
"""

from __future__ import annotations

import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

import audio
import database as db
import exercises
import progress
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
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&family=Tajawal:wght@400;500;700;800&display=swap');

html, body, [class*="css"], .stApp, .stMarkdown, .stText, .stButton {
  font-family: 'Cairo', 'Tajawal', sans-serif !important;
  direction: rtl;
  text-align: right;
}

.stApp {
  background:
    radial-gradient(circle at 12% 18%, rgba(255, 196, 120, 0.28) 0%, transparent 32%),
    radial-gradient(circle at 88% 12%, rgba(120, 210, 200, 0.28) 0%, transparent 30%),
    radial-gradient(circle at 70% 80%, rgba(255, 170, 180, 0.18) 0%, transparent 28%),
    linear-gradient(165deg, #FFF9F0 0%, #EAF7F4 48%, #FFF3E8 100%);
}

h1, h2, h3 { font-family: 'Cairo', sans-serif !important; font-weight: 800 !important; color: #2C3E50 !important; }

div[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #FFF7EC 0%, #E8F7F3 100%);
  border-left: 3px solid #F0D7B0;
}
div[data-testid="stSidebar"] .stButton > button {
  min-height: 3.2rem !important;
  font-size: 1.05rem !important;
  border-radius: 22px !important;
  background: #ffffff !important;
  box-shadow: 0 4px 0 #E2D2B8 !important;
}

.hero-card {
  background: linear-gradient(135deg, #5BB8C8 0%, #7ED0B0 55%, #FFC56D 100%);
  color: white;
  padding: 1.8rem 1.9rem;
  border-radius: 32px;
  margin-bottom: 1.3rem;
  box-shadow: 0 12px 0 rgba(74, 144, 164, 0.22), 0 18px 36px rgba(74, 144, 164, 0.18);
  border: 4px solid rgba(255,255,255,0.55);
  position: relative;
  overflow: hidden;
}
.hero-card::after {
  content: "⭐";
  position: absolute;
  left: 1.2rem;
  top: 0.8rem;
  font-size: 2rem;
  opacity: 0.85;
}
.hero-card h1 { color: white !important; margin: 0; font-size: 2.35rem; text-shadow: 0 2px 0 rgba(0,0,0,0.08); }
.hero-card p { color: #fffdf7; font-size: 1.2rem; margin-top: 0.45rem; font-weight: 700; }

.soft-card {
  background: #ffffff;
  border-radius: 28px;
  padding: 1.15rem 1.25rem;
  margin: 0.55rem 0 1rem;
  border: 3px solid #FFE2B8;
  box-shadow: 0 8px 0 #F3D7B0;
}
.soft-card.mint { border-color: #B8EADF; box-shadow: 0 8px 0 #9FD8CB; }
.soft-card.sky { border-color: #B9E3F2; box-shadow: 0 8px 0 #96D0E4; }
.soft-card.rose { border-color: #FFD0D8; box-shadow: 0 8px 0 #F5B8C4; }
.soft-card.lemon { border-color: #FFE6A3; box-shadow: 0 8px 0 #F0D57A; }

.big-letter, .word-display, .passage-display {
  background: #ffffff;
  border-radius: 32px;
  border: 4px solid #FFE0B0;
  box-shadow: 0 10px 0 #F0C98A;
  margin: 0.7rem 0 1rem;
}
.big-letter {
  font-size: 5.5rem;
  font-weight: 800;
  text-align: center;
  line-height: 1.35;
  color: #2C3E50;
  padding: 1.3rem;
}
.word-display {
  font-size: 3.2rem;
  font-weight: 800;
  text-align: center;
  line-height: 1.85;
  color: #1f3a45;
  padding: 1.5rem 1rem;
  letter-spacing: 0.03em;
}
.passage-display {
  font-size: 1.75rem;
  font-weight: 700;
  line-height: 2.25;
  padding: 1.45rem;
  color: #243842;
  border-color: #B9E3F2;
  box-shadow: 0 10px 0 #96D0E4;
}
.tashkeel-text .haraka { text-shadow: 0 0 0.5px currentColor; }
.ar-cluster { white-space: nowrap; }

.goal-chip {
  display: inline-block;
  background: linear-gradient(180deg, #FFF7D6 0%, #FFE8A3 100%);
  color: #8A6D1D;
  padding: 0.55rem 1.15rem;
  border-radius: 999px;
  font-weight: 800;
  margin-bottom: 0.85rem;
  border: 3px solid #F0D57A;
  box-shadow: 0 4px 0 #E5C65E;
  font-size: 1.08rem;
}
.feedback-ok {
  background: linear-gradient(180deg, #EAFBF2 0%, #D4F5E4 100%);
  border: 3px solid #8fd6ad;
  color: #1d6b45;
  padding: 1.1rem 1.25rem;
  border-radius: 24px;
  font-size: 1.25rem;
  font-weight: 800;
  box-shadow: 0 6px 0 #7BC49A;
}
.feedback-try {
  background: linear-gradient(180deg, #FFF8EC 0%, #FFE8C8 100%);
  border: 3px solid #f0c48a;
  color: #8a5a18;
  padding: 1.1rem 1.25rem;
  border-radius: 24px;
  font-size: 1.2rem;
  font-weight: 800;
  box-shadow: 0 6px 0 #E0B06E;
}
.plan-box {
  background: white;
  border-radius: 22px;
  padding: 1rem 1.15rem;
  margin: 0.45rem 0;
  border: 3px solid #FFE2B8;
  box-shadow: 0 5px 0 #F0D3A8;
  font-size: 1.08rem;
  font-weight: 700;
}
.plan-active {
  border-color: #7ED0B0;
  background: linear-gradient(180deg, #F3FFFB 0%, #E5F9F2 100%);
  box-shadow: 0 5px 0 #9FD8CB;
}
.star-row { font-size: 1.8rem; letter-spacing: 0.18rem; text-align: center; }
.badge-pill {
  display: inline-block;
  background: linear-gradient(180deg, #FFF4D6 0%, #FFE4A8 100%);
  border: 2px solid #F0D57A;
  color: #8A6D1D;
  padding: 0.4rem 0.9rem;
  border-radius: 999px;
  margin: 0.25rem;
  font-weight: 800;
  box-shadow: 0 3px 0 #E5C65E;
}
.companion {
  font-size: 4rem;
  text-align: center;
  line-height: 1.1;
}
.companion-card {
  background: linear-gradient(180deg, #FFFDF8 0%, #FFEFD2 100%);
  border: 4px solid #FFD28A;
  border-radius: 28px;
  padding: 1rem;
  text-align: center;
  box-shadow: 0 8px 0 #F0C98A;
}
.stat-card {
  background: #fff;
  border-radius: 22px;
  padding: 0.85rem 1rem;
  border: 3px solid #B9E3F2;
  box-shadow: 0 5px 0 #96D0E4;
  text-align: center;
  margin-top: 0.55rem;
}
.stat-card .label { color: #5a7a88; font-weight: 700; font-size: 0.95rem; }
.stat-card .value { color: #2C3E50; font-weight: 900; font-size: 1.55rem; }
.timer-box {
  background: linear-gradient(180deg, #FFFFFF 0%, #EAF8FF 100%);
  border-radius: 22px;
  padding: 0.85rem 1rem;
  border: 3px solid #B9E3F2;
  box-shadow: 0 5px 0 #96D0E4;
  text-align: center;
  font-weight: 800;
  font-size: 1.2rem;
  color: #2C3E50;
}
.section-title {
  font-size: 1.55rem;
  font-weight: 900;
  color: #2C3E50;
  margin: 0.4rem 0 0.9rem;
  display: inline-block;
  background: #fff;
  padding: 0.45rem 1rem;
  border-radius: 999px;
  border: 3px solid #FFE2B8;
  box-shadow: 0 4px 0 #F0D3A8;
}
.stButton > button {
  min-height: 4.2rem !important;
  font-size: 1.55rem !important;
  font-weight: 800 !important;
  border-radius: 24px !important;
  border: 3px solid #FFD28A !important;
  line-height: 1.35 !important;
  white-space: normal !important;
  padding: 0.7rem 1rem !important;
  background: #FFFDF8 !important;
  color: #2C3E50 !important;
  box-shadow: 0 6px 0 #F0C98A !important;
}
.stButton > button:hover {
  transform: translateY(-1px);
}
.stButton > button[kind="primary"] {
  background: linear-gradient(180deg, #6EC4D4 0%, #4A90A4 100%) !important;
  color: white !important;
  border-color: #3a7a8c !important;
  box-shadow: 0 6px 0 #347388 !important;
}
div[data-testid="stHorizontalBlock"] .stButton > button {
  min-height: 5rem !important;
  font-size: 1.85rem !important;
  font-weight: 800 !important;
  border-radius: 26px !important;
}
.lesson-nav {
  background: linear-gradient(180deg, #FFFFFF 0%, #FFF6E8 100%);
  border: 3px solid #FFE2B8;
  border-radius: 24px;
  padding: 0.95rem 1.1rem;
  margin: 0.4rem 0 1rem;
  box-shadow: 0 6px 0 #F0D3A8;
  font-size: 1.15rem;
  font-weight: 800;
}
.lesson-card {
  background: linear-gradient(180deg, #FFFFFF 0%, #FFF9F0 100%);
  border: 3px solid #FFE2B8;
  border-radius: 24px;
  padding: 1rem 1.1rem;
  margin: 0.35rem 0 0.55rem;
  font-size: 1.18rem;
  font-weight: 800;
  box-shadow: 0 7px 0 #F0D3A8;
  min-height: 4.5rem;
}
.lesson-card .emoji {
  font-size: 2rem;
  display: inline-block;
  margin-left: 0.35rem;
}
.lesson-card .sub {
  display: block;
  margin-top: 0.35rem;
  color: #6a7f88;
  font-size: 0.95rem;
  font-weight: 700;
}
.lesson-card.current {
  border-color: #7ED0B0;
  background: linear-gradient(180deg, #F3FFFB 0%, #E5F9F2 100%);
  box-shadow: 0 7px 0 #9FD8CB;
}
.lesson-card.c1 { border-color: #FFD0D8; box-shadow: 0 7px 0 #F5B8C4; }
.lesson-card.c2 { border-color: #B9E3F2; box-shadow: 0 7px 0 #96D0E4; }
.lesson-card.c3 { border-color: #B8EADF; box-shadow: 0 7px 0 #9FD8CB; }
.lesson-card.c4 { border-color: #FFE6A3; box-shadow: 0 7px 0 #F0D57A; }
.card-print {
  background: white;
  border: 3px dashed #F0C98A;
  border-radius: 22px;
  padding: 1.1rem;
  margin-bottom: 0.9rem;
  page-break-inside: avoid;
  box-shadow: 0 5px 0 #F3D7B0;
}
.action-row-card {
  background: #fff;
  border-radius: 28px;
  padding: 1rem;
  border: 3px solid #B8EADF;
  box-shadow: 0 8px 0 #9FD8CB;
  margin: 0.8rem 0 1.1rem;
}
.tashkeel-legend {
  border-radius: 20px !important;
  border: 3px solid #FFE2B8 !important;
  box-shadow: 0 5px 0 #F0D3A8;
}
hr { border: none; border-top: 3px dotted #F0D3A8; margin: 1.1rem 0; }
div[data-testid="stMetric"] {
  background: #fff;
  border: 3px solid #B9E3F2;
  border-radius: 22px;
  padding: 0.6rem 0.8rem;
  box-shadow: 0 5px 0 #96D0E4;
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
        "sound_enabled": True,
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


def open_lesson(level_id: int, auto_start: bool = False) -> None:
    """فتح أي درس بحرية (بدون شرط إتقان السابق)."""
    level = get_level(level_id)
    st.session_state.level_id = level_id
    db.update_child(current_level=level_id)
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
        if nxt:
            nxt_level = get_level(nxt)
            if st.button(
                f"التالي: {nxt_level['name']} ⬅️",
                key=f"nav_next_{lid}",
                type="primary",
                use_container_width=True,
            ):
                open_lesson(nxt)
                st.rerun()
        else:
            st.button("⬅️ نهاية المنهج", key=f"nav_next_dis_{lid}", disabled=True, use_container_width=True)


def play_sfx(name: str) -> None:
    if st.session_state.get("sound_enabled", True):
        audio.play_html_auto(name)


def companion_emoji() -> str:
    return COMPANIONS.get(st.session_state.companion, COMPANIONS["قطة"])["emoji"]


def companion_cheer() -> str:
    return COMPANIONS.get(st.session_state.companion, COMPANIONS["قطة"])["cheer"]


# ─────────────────────────────────────────────
# الشريط الجانبي
# ─────────────────────────────────────────────

def render_sidebar() -> None:
    with st.sidebar:
        level = get_level(st.session_state.level_id)
        st.markdown(
            f"""
            <div class="companion-card">
              <div class="companion">{companion_emoji()}</div>
              <div style="font-size:1.25rem;font-weight:900;margin-top:0.2rem;">{st.session_state.child_name}</div>
              <div style="color:#6a7f88;font-weight:700;font-size:0.95rem;margin-top:0.25rem;">
                {level.get('icon','📖')} الدرس {level['id']}: {level['name']}
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("")

        if st.button("🏠 الرئيسية", use_container_width=True):
            go("home")
            st.rerun()
        if st.button("🗺️ كل الدروس", use_container_width=True, type="primary"):
            go("lessons")
            st.rerun()
        if st.button("📅 جلسة اليوم", use_container_width=True):
            go("session")
            st.rerun()
        if st.button("🔎 تقييم أولي", use_container_width=True):
            go("assessment")
            st.rerun()

        st.markdown("#### الدروس")
        for lvl in LEVELS:
            label = f"{lvl['icon']} {lvl['id']}. {lvl['name']}"
            if st.button(label, key=f"side_lesson_{lvl['id']}", use_container_width=True):
                open_lesson(lvl["id"])
                st.rerun()

        st.markdown("---")
        if st.button("🔁 قراءة متكررة", use_container_width=True):
            go("repeated")
            st.rerun()
        if st.button("🌟 تقدمي", use_container_width=True):
            go("progress")
            st.rerun()
        if st.button("👨‍👩‍👧 وضع الوالد", use_container_width=True):
            go("parent")
            st.rerun()

        st.markdown("---")
        st.session_state.sound_enabled = st.toggle(
            "أصوات تفاعلية", value=st.session_state.get("sound_enabled", True)
        )
        if st.session_state.session_active:
            if st.button("😴 أنا تعبت", use_container_width=True):
                st.session_state.tired = True
                end_session_gently()
                go("progress")
                st.rerun()
            if st.button("🔀 غيّر الدرس الآن", use_container_width=True):
                reset_practice(keep_stars=True)
                go("lessons")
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


def render_exercise_card(ex: dict, key_prefix: str, level_id: int | None = None) -> None:
    """يعرض تمرينًا واحدًا مع تغذية راجعة فورية."""
    show_goal(ex.get("prompt", ""))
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
                st.markdown(f"<div class='companion'>{companion_emoji()}</div>", unsafe_allow_html=True)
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
            lid = level_id or st.session_state.level_id
            progress.record_answer(
                lid, ex, result["is_correct"], attempts=st.session_state.get("attempts", 1)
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
    st.markdown(
        """
        <div class="hero-card">
          <h1>📖 سامي يقرأ</h1>
          <p>مغامرة يومية ممتعة للقراءة — 15 دقيقة فقط 🌟</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    child = db.get_child()
    c1, c2 = st.columns([2, 1])
    with c1:
        st.markdown('<div class="soft-card sky">', unsafe_allow_html=True)
        st.markdown("#### ✏️ بطاقة الطفل")
        name = st.text_input("اسم الطفل", value=st.session_state.child_name)
        companion = st.selectbox(
            "الشخصية المرافقة",
            list(COMPANIONS.keys()),
            index=list(COMPANIONS.keys()).index(st.session_state.companion)
            if st.session_state.companion in COMPANIONS
            else 0,
        )
        level_names = {l["id"]: f"{l['id']}. {l['name']}" for l in LEVELS}
        level_id = st.selectbox(
            "المستوى",
            options=list(level_names.keys()),
            format_func=lambda i: level_names[i],
            index=max(0, st.session_state.level_id - 1),
        )
        if st.button("حفظ الإعدادات", use_container_width=True):
            st.session_state.child_name = name.strip() or "سامي"
            st.session_state.companion = companion
            st.session_state.level_id = level_id
            db.update_child(
                name=st.session_state.child_name,
                companion=companion,
                current_level=level_id,
            )
            play_sfx("click")
            st.success("تم الحفظ ✨")
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        dash = progress.dashboard()
        today_stars = dash["weekly_stars"][-1]["stars"] if dash["weekly_stars"] else 0
        st.markdown(
            f"""
            <div class="companion-card">
              <div class="companion">{COMPANIONS[companion]['emoji']}</div>
              <div style="font-weight:900;font-size:1.15rem;margin-top:0.3rem;">{COMPANIONS[companion]['cheer']}</div>
            </div>
            <div class="stat-card">
              <div class="label">دقة المستوى</div>
              <div class="value">{int(dash['accuracy'] * 100)}%</div>
            </div>
            <div class="stat-card" style="border-color:#FFE6A3;box-shadow:0 5px 0 #F0D57A;">
              <div class="label">نجوم اليوم</div>
              <div class="value">{"⭐" * min(5, max(1, today_stars)) if today_stars else "☆"} {today_stars}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown('<div class="action-row-card">', unsafe_allow_html=True)
    st.markdown("#### 🎮 ماذا نفعل الآن؟")
    b1, b2, b3 = st.columns(3)
    with b1:
        if st.button("🚀 ابدأ جلسة اليوم", type="primary", use_container_width=True):
            go("session")
            st.rerun()
    with b2:
        if not child.get("assessment_done"):
            if st.button("🔎 ابدأ التقييم الأولي", use_container_width=True):
                go("assessment")
                st.rerun()
        else:
            if st.button("🌟 شاهد تقدمي", use_container_width=True):
                go("progress")
                st.rerun()
    with b3:
        if st.button("👨‍👩‍👧 وضع الوالد", use_container_width=True):
            go("parent")
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    level = get_level(st.session_state.level_id)
    st.markdown(
        f"<div class='soft-card mint'><b>🎯 هدف المستوى الحالي:</b> {level['goal']}<br/>"
        f"<span style='color:#567;font-weight:700'>{level['child_explain']}</span></div>",
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-title">📚 بطاقات الدروس</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    for i, lvl in enumerate(LEVELS):
        with cols[i % 3]:
            tone = f"c{(i % 4) + 1}"
            current = " current" if lvl["id"] == st.session_state.level_id else ""
            st.markdown(
                f"<div class='lesson-card {tone}{current}'>"
                f"<span class='emoji'>{lvl['icon']}</span>"
                f"الدرس {lvl['id']}<br/>{lvl['name']}"
                f"<span class='sub'>{lvl['goal']}</span></div>",
                unsafe_allow_html=True,
            )
            if st.button("افتح البطاقة ✨", key=f"home_open_{lvl['id']}", use_container_width=True):
                open_lesson(lvl["id"])
                st.rerun()


def page_lessons() -> None:
    st.markdown('<div class="section-title">🗺️ خريطة الدروس</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="soft-card lemon">يمكنك فتح أي بطاقة درس في أي وقت — التنقل حر وممتع 🎈</div>',
        unsafe_allow_html=True,
    )
    current = st.session_state.level_id
    for i, lvl in enumerate(LEVELS):
        tone = f"c{(i % 4) + 1}"
        cls = f"lesson-card {tone} current" if lvl["id"] == current else f"lesson-card {tone}"
        st.markdown(
            f"<div class='{cls}'>"
            f"<span class='emoji'>{lvl['icon']}</span>"
            f"<b>الدرس {lvl['id']}: {lvl['name']}</b>"
            f"<span class='sub'>{lvl['goal']}</span></div>",
            unsafe_allow_html=True,
        )
        b1, b2 = st.columns(2)
        with b1:
            if st.button("فتح البطاقة", key=f"map_open_{lvl['id']}", use_container_width=True):
                open_lesson(lvl["id"])
                st.rerun()
        with b2:
            if st.button("ابدأ اللعب فورًا 🚀", key=f"map_start_{lvl['id']}", type="primary", use_container_width=True):
                open_lesson(lvl["id"], auto_start=True)
                st.rerun()


def page_assessment() -> None:
    st.markdown("<div class='section-title'>🔎 التقييم الأولي</div>", unsafe_allow_html=True)
    show_goal("نتعرّف على نقط قوتك لنختار أفضل بداية")

    if not st.session_state.assessment_items:
        st.info("اختبار قصير ولطيف — بدون رسائل سلبية. يمكنك التوقف في أي وقت.")
        if st.button("ابدأ التقييم", type="primary", use_container_width=True):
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
        if st.button("ابدأ من هذا المستوى", type="primary", use_container_width=True):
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
    st.markdown('<div class="section-title">📅 جلسة اليوم (15 دقيقة)</div>', unsafe_allow_html=True)
    level = get_level(st.session_state.level_id)
    render_lesson_nav(level["id"])
    show_goal(level["goal"])
    session_timer_box()

    plan = progress.build_today_plan(st.session_state.level_id)
    st.markdown('<div class="soft-card mint"><b>🧩 بطاقات خطة اليوم</b></div>', unsafe_allow_html=True)
    for i, block in enumerate(plan):
        cls = "plan-box plan-active" if block.get("active") else "plan-box"
        st.markdown(
            f"<div class='{cls}'>{block['icon']} <b>{block['title']}</b> — {block['minutes']} دقائق</div>",
            unsafe_allow_html=True,
        )

    if not st.session_state.session_active:
        due = db.get_due_reviews(limit=5)
        if due:
            st.info(f"لديك {len(due)} عناصر للمراجعة اليوم — سنضيفها بلطف داخل الجلسة.")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("ابدأ الجلسة الآن", type="primary", use_container_width=True):
                weak = db.get_due_reviews(limit=5) or db.get_weak_items(limit=5)
                exs = exercises.generate_for_level(level, count=14, weak_items=weak)
                if not any(e.get("type") == "repeated_reading" for e in exs):
                    exs.append(exercises.make_repeated_reading())
                start_practice_set(exs, "session")
                play_sfx("star")
                st.rerun()
        with c2:
            if st.button("🗺️ اختر درسًا آخر", use_container_width=True):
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
    st.caption(f"تمرين {idx + 1} من {len(exs)} — {level['name']}")
    st.progress(idx / max(1, len(exs)))

    if ex.get("type") == "repeated_reading":
        render_repeated_inline(ex)
        return

    render_exercise_card(ex, key_prefix=f"sess_{idx}", level_id=level["id"])

    st.markdown("---")
    if st.button("😴 أنا تعبت — احفظ وأوقف بلطف", use_container_width=True):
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
        if st.button("▶️ ابدأ التوقيت", key=f"rr_start_{round_n}", use_container_width=True):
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
        if st.button("✅ أنهيت هذه الجولة", key=f"rr_done_{round_n}", type="primary", use_container_width=True):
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
    """شاشة درس موحّدة مع تنقل حر وبدء تمارين."""
    level = get_level(level_id)
    st.session_state.level_id = level_id
    tone = f"c{((level_id - 1) % 4) + 1}"
    st.markdown(
        f"<div class='lesson-card {tone} current' style='text-align:center;font-size:1.35rem;'>"
        f"<span class='emoji' style='font-size:2.4rem;display:block;margin-bottom:0.3rem;'>{level.get('icon', '📚')}</span>"
        f"الدرس {level['id']}: {level['name']}"
        f"<span class='sub'>{level['child_explain']}</span></div>",
        unsafe_allow_html=True,
    )
    render_lesson_nav(level_id)
    show_goal(level["goal"])

    # إذا كانت جلسة هذا الدرس نشطة أكملها، وإلا اعرض أزرار البدء
    active_here = (
        st.session_state.session_active
        and st.session_state.page == level.get("page")
        and st.session_state.session_exercises
    )
    if active_here:
        _run_active_practice()
        return

    # إن وُجدت جلسة لدرس آخر، أوقفها بهدوء
    if st.session_state.session_active:
        reset_practice(keep_stars=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("🚀 ابدأ التمارين", type="primary", use_container_width=True, key=f"start_lvl_{level_id}"):
            weak = db.get_due_reviews(limit=3) or db.get_weak_items(limit=3)
            exs = exercises.generate_for_level(level, count=12, weak_items=weak)
            start_practice_set(exs, level["page"])
            play_sfx("star")
            st.rerun()
    with c2:
        if st.button("➡️ درس سابق", use_container_width=True, key=f"land_prev_{level_id}"):
            if level_id > 1:
                open_lesson(level_id - 1)
                st.rerun()
    with c3:
        nxt = next_level_id(level_id)
        if st.button("درس تالٍ ⬅️", use_container_width=True, key=f"land_next_{level_id}"):
            if nxt:
                open_lesson(nxt)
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

    if st.button("ابدأ القراءة المتكررة", type="primary", use_container_width=True):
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
        st.success("انتهت المجموعة! أحسنت")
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
    if st.button("😴 أنا تعبت", key=f"tired_{st.session_state.page}"):
        st.session_state.tired = True
        end_session_gently()
        go("progress")
        st.rerun()


def page_progress_dash() -> None:
    st.markdown('<div class="section-title">🌟 لوحة تقدمي</div>', unsafe_allow_html=True)
    dash = progress.dashboard()
    child = dash["child"]
    level = dash["level"]

    st.markdown(
        f"""
        <div class="soft-card rose" style="text-align:center;">
          <div class="companion">{companion_emoji()}</div>
          <div style="font-size:1.3rem;font-weight:900;">{child.get('name','سامي')} — بطل القراءة</div>
          <div style="margin-top:0.35rem;font-weight:700;color:#6a7f88;">
            {level.get('icon','📖')} الدرس {level['id']}: {level['name']}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ملخص آخر جلسة
    last = st.session_state.get("last_session_result")
    if last:
        s = last["summary"]
        st.markdown(
            f"<div class='feedback-ok'>{companion_emoji()} أحسنت اليوم! "
            f"تمارين: {s['exercises_done']} — إجابات صحيحة: {s['correct_count']} — "
            f"نجوم: {s['stars']} — وقت: {s['duration_seconds'] // 60} د</div>",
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
        pills = " ".join(
            f"<span class='badge-pill'>🏅 {b['badge_name']}</span>" for b in dash["badges"]
        )
        st.markdown(pills, unsafe_allow_html=True)
    else:
        st.caption("لم تُجمع شارات بعد — كل مستوى يمنحك شارة عند الإتقان.")

    st.markdown("#### يحتاج مراجعة")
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
            if nxt and st.button("فتح الدرس التالي مباشرة", use_container_width=True):
                open_lesson(nxt)
                st.rerun()
    with c2:
        if st.button("🗺️ اختيار أي درس", use_container_width=True):
            go("lessons")
            st.rerun()


def page_parent() -> None:
    st.markdown("<div class='section-title'>👨‍👩‍👧 وضع الوالد</div>", unsafe_allow_html=True)
    st.caption("هذه الشاشة للكبار فقط — لمساعدة الطفل دون ضغط.")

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
        level_id = st.selectbox(
            "تعيين المستوى",
            options=[l["id"] for l in LEVELS],
            format_func=lambda i: f"{i}. {get_level(i)['name']}",
            index=child.get("current_level", 1) - 1,
        )
        minutes = st.slider("مدة الجلسة اليومية (دقائق)", 10, 25, int(child.get("session_minutes", 15)))
        if st.button("حفظ إعدادات الوالد", type="primary"):
            db.update_child(current_level=level_id, session_minutes=minutes)
            st.session_state.level_id = level_id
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
            st.markdown(
                f"<div class='card-print'><div style='font-size:1.8rem;font-weight:800'>{card['front']}</div>"
                f"<div style='color:#666;margin-top:0.6rem'>{card['category']}</div>"
                f"<hr/><div>{card['back']}</div></div>",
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
    }
    routes.get(page, page_home)()


if __name__ == "__main__":
    main()
