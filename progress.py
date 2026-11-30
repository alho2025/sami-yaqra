"""منطق التقدم والشارات والجلسات اليومية."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import database as db
from curriculum import LEVELS, get_level, next_level_id


def ensure_ready() -> dict[str, Any]:
    db.init_db()
    return db.get_child()


def can_advance(level_id: int, child_id: int = 1) -> tuple[bool, str]:
    level = get_level(level_id)
    rule = level["success_rule"]
    accuracy = db.get_level_accuracy(level_id, child_id=child_id, recent=rule["min_exercises"])
    # عدد التمارين الأخيرة
    conn = db.get_connection()
    row = conn.execute(
        """
        SELECT COUNT(*) AS c FROM exercise_results
        WHERE child_id = ? AND level_id = ?
        """,
        (child_id, level_id),
    ).fetchone()
    conn.close()
    count = row["c"] if row else 0

    if count < rule["min_exercises"]:
        return False, f"أَكْمِلْ {rule['min_exercises'] - count} تَمْرِينًا إِضَافِيًّا عَلَى الْأَقَلِّ."
    if accuracy < rule["min_accuracy"]:
        pct = int(rule["min_accuracy"] * 100)
        return False, f"نَحْتَاجُ دِقَّةً حَوَالَيْ {pct} قَبْلَ الِانْتِقَالِ. دِقَّتُكَ الْآنَ {int(accuracy * 100)}."
    return True, "يُمْكِنُكَ الِانْتِقَالُ إِلَى الْمُسْتَوَى التَّالِي!"


def try_advance(child_id: int = 1) -> dict[str, Any]:
    child = db.get_child(child_id)
    level_id = child.get("current_level", 1)
    ok, msg = can_advance(level_id, child_id)
    if not ok:
        return {"advanced": False, "message": msg, "level_id": level_id}

    level = get_level(level_id)
    db.award_badge(level["badge_key"], level["badge"], child_id=child_id)
    nxt = next_level_id(level_id)
    if nxt is None:
        return {
            "advanced": False,
            "message": "أَنْهَيْتَ كُلَّ الْمُسْتَوَيَاتِ! أَنْتَ بَطَلُ الْقِرَاءَةِ",
            "level_id": level_id,
            "badge": level["badge"],
        }
    db.update_child(child_id, current_level=nxt)
    return {
        "advanced": True,
        "message": f"انْتَقَلْتَ إِلَى: {get_level(nxt)['name']}",
        "level_id": nxt,
        "badge": level["badge"],
    }


def record_answer(
    level_id: int,
    exercise: dict[str, Any],
    is_correct: bool,
    attempts: int = 1,
    child_id: int = 1,
) -> dict[str, Any]:
    db.log_exercise(
        level_id=level_id,
        exercise_type=exercise.get("type", "unknown"),
        item_key=exercise.get("item_key", exercise.get("id", "x")),
        is_correct=is_correct,
        attempts=attempts,
        child_id=child_id,
    )
    stars = 0
    if is_correct:
        stars = 1 if attempts == 1 else 1
        db.add_stars(stars, child_id=child_id)
    return {"stars_gained": stars}


def session_summary(state: dict[str, Any]) -> dict[str, Any]:
    started = state.get("session_started_at")
    duration = 0
    if started:
        duration = int((datetime.now() - started).total_seconds())
    return {
        "duration_seconds": duration,
        "exercises_done": state.get("exercises_done", 0),
        "correct_count": state.get("correct_count", 0),
        "stars": state.get("session_stars", 0),
        "tired": state.get("tired", False),
    }


def finish_session(state: dict[str, Any], child_id: int = 1) -> dict[str, Any]:
    summary = session_summary(state)
    sid = state.get("session_db_id")
    if sid:
        db.finish_session_log(
            session_id=sid,
            duration_seconds=summary["duration_seconds"],
            stars=summary["stars"],
            exercises_done=summary["exercises_done"],
            correct_count=summary["correct_count"],
            notes="تعبت" if summary["tired"] else "اكتملت",
        )
    advance = try_advance(child_id)
    return {"summary": summary, "advance": advance}


def dashboard(child_id: int = 1) -> dict[str, Any]:
    child = db.get_child(child_id)
    level = get_level(child.get("current_level", 1))
    weekly = db.get_weekly_stars(child_id)
    badges = db.get_badges(child_id)
    weak = db.get_weak_items(child_id, limit=15)
    due = db.get_due_reviews(child_id, limit=5)
    ok, gate_msg = can_advance(level["id"], child_id)
    accuracy = db.get_level_accuracy(level["id"], child_id, recent=20)
    return {
        "child": child,
        "level": level,
        "weekly_stars": weekly,
        "badges": badges,
        "weak_items": weak,
        "due_reviews": due,
        "can_advance": ok,
        "gate_message": gate_msg,
        "accuracy": accuracy,
        "all_levels": LEVELS,
    }


def build_today_plan(level_id: int) -> list[dict[str, Any]]:
    from curriculum import SESSION_PLAN

    level = get_level(level_id)
    focus = set(level.get("session_focus", []))
    plan = []
    for block in SESSION_PLAN:
        plan.append(
            {
                **block,
                "active": block["key"] in focus or block["key"] == "reward",
                "level_name": level["name"],
            }
        )
    # تأكد من وجود كل الأقسام الأساسية حتى لو لم تكن في focus
    if not any(p["active"] for p in plan):
        for p in plan:
            p["active"] = True
    return plan
