"""قاعدة بيانات SQLite لتطبيق سامي يقرأ."""

from __future__ import annotations

import json
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

def _resolve_db_path() -> Path:
    """مسار قابل للكتابة محليًا وعلى Streamlit Cloud."""
    candidates = [
        Path(__file__).parent / "sami_reads.db",
        Path.home() / ".sami_yaqra" / "sami_reads.db",
        Path("/tmp") / "sami_yaqra_reads.db",
    ]
    for path in candidates:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            # اختبار كتابة سريع
            probe = path.parent / ".write_probe"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink(missing_ok=True)
            return path
        except OSError:
            continue
    return candidates[-1]


DB_PATH = _resolve_db_path()


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS child (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL DEFAULT 'سامي',
            companion TEXT NOT NULL DEFAULT 'قطة',
            current_level INTEGER NOT NULL DEFAULT 1,
            session_minutes INTEGER NOT NULL DEFAULT 15,
            assessment_done INTEGER NOT NULL DEFAULT 0,
            assessment_result TEXT,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            child_id INTEGER NOT NULL,
            session_date TEXT NOT NULL,
            duration_seconds INTEGER NOT NULL DEFAULT 0,
            stars INTEGER NOT NULL DEFAULT 0,
            exercises_done INTEGER NOT NULL DEFAULT 0,
            correct_count INTEGER NOT NULL DEFAULT 0,
            notes TEXT,
            FOREIGN KEY (child_id) REFERENCES child(id)
        );

        CREATE TABLE IF NOT EXISTS exercise_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            child_id INTEGER NOT NULL,
            level_id INTEGER NOT NULL,
            exercise_type TEXT NOT NULL,
            item_key TEXT NOT NULL,
            is_correct INTEGER NOT NULL,
            attempts INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            FOREIGN KEY (child_id) REFERENCES child(id)
        );

        CREATE TABLE IF NOT EXISTS review_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            child_id INTEGER NOT NULL,
            item_type TEXT NOT NULL,
            item_key TEXT NOT NULL,
            item_payload TEXT,
            next_review TEXT NOT NULL,
            interval_days INTEGER NOT NULL DEFAULT 2,
            times_wrong INTEGER NOT NULL DEFAULT 1,
            times_correct INTEGER NOT NULL DEFAULT 0,
            resolved INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (child_id) REFERENCES child(id)
        );

        CREATE TABLE IF NOT EXISTS badges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            child_id INTEGER NOT NULL,
            badge_key TEXT NOT NULL,
            badge_name TEXT NOT NULL,
            earned_at TEXT NOT NULL,
            UNIQUE(child_id, badge_key),
            FOREIGN KEY (child_id) REFERENCES child(id)
        );

        CREATE TABLE IF NOT EXISTS repeated_reading (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            child_id INTEGER NOT NULL,
            text_id TEXT NOT NULL,
            round_number INTEGER NOT NULL,
            correct_words INTEGER NOT NULL,
            total_words INTEGER NOT NULL,
            seconds REAL NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (child_id) REFERENCES child(id)
        );

        CREATE TABLE IF NOT EXISTS parent_content (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content_type TEXT NOT NULL,
            title TEXT,
            body TEXT NOT NULL,
            level_id INTEGER DEFAULT 1,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS daily_stars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            child_id INTEGER NOT NULL,
            day TEXT NOT NULL,
            stars INTEGER NOT NULL DEFAULT 0,
            UNIQUE(child_id, day),
            FOREIGN KEY (child_id) REFERENCES child(id)
        );
        """
    )

    cur.execute("SELECT COUNT(*) AS c FROM child")
    if cur.fetchone()["c"] == 0:
        cur.execute(
            """
            INSERT INTO child (id, name, companion, current_level, session_minutes,
                               assessment_done, created_at)
            VALUES (1, 'سامي', 'قطة', 1, 15, 0, ?)
            """,
            (datetime.now().isoformat(),),
        )

    _ensure_child_columns(conn)
    conn.commit()
    conn.close()


def _ensure_child_columns(conn: sqlite3.Connection) -> None:
    cols = {row[1] for row in conn.execute("PRAGMA table_info(child)")}
    if "unlocked_through" not in cols:
        conn.execute(
            "ALTER TABLE child ADD COLUMN unlocked_through INTEGER NOT NULL DEFAULT 1"
        )
        conn.execute("UPDATE child SET unlocked_through = current_level")
    if "syllable_unlocked" not in cols:
        conn.execute(
            "ALTER TABLE child ADD COLUMN syllable_unlocked INTEGER NOT NULL DEFAULT 1"
        )
    if "sound_on" not in cols:
        conn.execute("ALTER TABLE child ADD COLUMN sound_on INTEGER NOT NULL DEFAULT 1")


def get_child(child_id: int = 1) -> dict[str, Any]:
    conn = get_connection()
    row = conn.execute("SELECT * FROM child WHERE id = ?", (child_id,)).fetchone()
    conn.close()
    return dict(row) if row else {}


def update_child(child_id: int = 1, **fields: Any) -> None:
    if not fields:
        return
    cols = ", ".join(f"{k} = ?" for k in fields)
    values = list(fields.values()) + [child_id]
    conn = get_connection()
    conn.execute(f"UPDATE child SET {cols} WHERE id = ?", values)
    conn.commit()
    conn.close()


def save_assessment(result: dict[str, Any], suggested_level: int, child_id: int = 1) -> None:
    update_child(
        child_id,
        assessment_done=1,
        assessment_result=json.dumps(result, ensure_ascii=False),
        current_level=suggested_level,
    )


def log_exercise(
    level_id: int,
    exercise_type: str,
    item_key: str,
    is_correct: bool,
    attempts: int = 1,
    child_id: int = 1,
) -> None:
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO exercise_results
        (child_id, level_id, exercise_type, item_key, is_correct, attempts, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            child_id,
            level_id,
            exercise_type,
            item_key,
            1 if is_correct else 0,
            attempts,
            datetime.now().isoformat(),
        ),
    )
    conn.commit()
    conn.close()

    if not is_correct:
        enqueue_review(exercise_type, item_key, child_id=child_id)
    else:
        mark_review_correct(exercise_type, item_key, child_id=child_id)


def enqueue_review(
    item_type: str,
    item_key: str,
    payload: dict | None = None,
    child_id: int = 1,
) -> None:
    conn = get_connection()
    existing = conn.execute(
        """
        SELECT id, times_wrong, interval_days FROM review_queue
        WHERE child_id = ? AND item_type = ? AND item_key = ? AND resolved = 0
        """,
        (child_id, item_type, item_key),
    ).fetchone()

    next_day = (date.today() + timedelta(days=2)).isoformat()
    if existing:
        conn.execute(
            """
            UPDATE review_queue
            SET times_wrong = ?, next_review = ?, interval_days = 2
            WHERE id = ?
            """,
            (existing["times_wrong"] + 1, next_day, existing["id"]),
        )
    else:
        conn.execute(
            """
            INSERT INTO review_queue
            (child_id, item_type, item_key, item_payload, next_review,
             interval_days, times_wrong)
            VALUES (?, ?, ?, ?, ?, 2, 1)
            """,
            (
                child_id,
                item_type,
                item_key,
                json.dumps(payload or {}, ensure_ascii=False),
                next_day,
            ),
        )
    conn.commit()
    conn.close()


def mark_review_correct(item_type: str, item_key: str, child_id: int = 1) -> None:
    conn = get_connection()
    row = conn.execute(
        """
        SELECT id, times_correct, interval_days FROM review_queue
        WHERE child_id = ? AND item_type = ? AND item_key = ? AND resolved = 0
        """,
        (child_id, item_type, item_key),
    ).fetchone()
    if not row:
        conn.close()
        return

    times_correct = row["times_correct"] + 1
    if times_correct >= 2:
        conn.execute(
            "UPDATE review_queue SET resolved = 1, times_correct = ? WHERE id = ?",
            (times_correct, row["id"]),
        )
    else:
        # مراجعة بعد أسبوع بعد نجاح جزئي
        next_day = (date.today() + timedelta(days=7)).isoformat()
        conn.execute(
            """
            UPDATE review_queue
            SET times_correct = ?, next_review = ?, interval_days = 7
            WHERE id = ?
            """,
            (times_correct, next_day, row["id"]),
        )
    conn.commit()
    conn.close()


def get_due_reviews(child_id: int = 1, limit: int = 5) -> list[dict[str, Any]]:
    today = date.today().isoformat()
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT * FROM review_queue
        WHERE child_id = ? AND resolved = 0 AND next_review <= ?
        ORDER BY times_wrong DESC, next_review ASC
        LIMIT ?
        """,
        (child_id, today, limit),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_weak_items(child_id: int = 1, limit: int = 20) -> list[dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT item_type, item_key, times_wrong, times_correct, next_review, resolved
        FROM review_queue
        WHERE child_id = ?
        ORDER BY resolved ASC, times_wrong DESC
        LIMIT ?
        """,
        (child_id, limit),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_stars(amount: int, child_id: int = 1) -> int:
    today = date.today().isoformat()
    conn = get_connection()
    row = conn.execute(
        "SELECT stars FROM daily_stars WHERE child_id = ? AND day = ?",
        (child_id, today),
    ).fetchone()
    if row:
        new_stars = row["stars"] + amount
        conn.execute(
            "UPDATE daily_stars SET stars = ? WHERE child_id = ? AND day = ?",
            (new_stars, child_id, today),
        )
    else:
        new_stars = amount
        conn.execute(
            "INSERT INTO daily_stars (child_id, day, stars) VALUES (?, ?, ?)",
            (child_id, today, new_stars),
        )
    conn.commit()
    conn.close()
    return new_stars


def get_weekly_stars(child_id: int = 1) -> list[dict[str, Any]]:
    start = (date.today() - timedelta(days=6)).isoformat()
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT day, stars FROM daily_stars
        WHERE child_id = ? AND day >= ?
        ORDER BY day ASC
        """,
        (child_id, start),
    ).fetchall()
    conn.close()
    by_day = {r["day"]: r["stars"] for r in rows}
    result = []
    for i in range(6, -1, -1):
        d = (date.today() - timedelta(days=i)).isoformat()
        result.append({"day": d, "stars": by_day.get(d, 0)})
    return result


def award_badge(badge_key: str, badge_name: str, child_id: int = 1) -> bool:
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO badges (child_id, badge_key, badge_name, earned_at)
            VALUES (?, ?, ?, ?)
            """,
            (child_id, badge_key, badge_name, datetime.now().isoformat()),
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False


def get_badges(child_id: int = 1) -> list[dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM badges WHERE child_id = ? ORDER BY earned_at DESC",
        (child_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def save_repeated_reading(
    text_id: str,
    round_number: int,
    correct_words: int,
    total_words: int,
    seconds: float,
    child_id: int = 1,
) -> None:
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO repeated_reading
        (child_id, text_id, round_number, correct_words, total_words, seconds, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            child_id,
            text_id,
            round_number,
            correct_words,
            total_words,
            seconds,
            datetime.now().isoformat(),
        ),
    )
    conn.commit()
    conn.close()


def get_repeated_reading_stats(text_id: str, child_id: int = 1) -> list[dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT round_number, correct_words, total_words, seconds, created_at
        FROM repeated_reading
        WHERE child_id = ? AND text_id = ?
        ORDER BY created_at DESC
        LIMIT 9
        """,
        (child_id, text_id),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def start_session_log(child_id: int = 1) -> int:
    conn = get_connection()
    cur = conn.execute(
        """
        INSERT INTO sessions (child_id, session_date, duration_seconds, stars)
        VALUES (?, ?, 0, 0)
        """,
        (child_id, date.today().isoformat()),
    )
    sid = cur.lastrowid
    conn.commit()
    conn.close()
    return int(sid or 0)


def finish_session_log(
    session_id: int,
    duration_seconds: int,
    stars: int,
    exercises_done: int,
    correct_count: int,
    notes: str = "",
) -> None:
    conn = get_connection()
    conn.execute(
        """
        UPDATE sessions
        SET duration_seconds = ?, stars = ?, exercises_done = ?,
            correct_count = ?, notes = ?
        WHERE id = ?
        """,
        (duration_seconds, stars, exercises_done, correct_count, notes, session_id),
    )
    conn.commit()
    conn.close()


def get_error_report(child_id: int = 1) -> list[dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT exercise_type, item_key,
               SUM(CASE WHEN is_correct = 0 THEN 1 ELSE 0 END) AS wrongs,
               SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) AS rights,
               COUNT(*) AS total
        FROM exercise_results
        WHERE child_id = ?
        GROUP BY exercise_type, item_key
        HAVING wrongs > 0
        ORDER BY wrongs DESC
        LIMIT 50
        """,
        (child_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_parent_content(
    content_type: str,
    body: str,
    title: str = "",
    level_id: int = 1,
) -> None:
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO parent_content (content_type, title, body, level_id, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (content_type, title, body, level_id, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def list_parent_content(content_type: str | None = None) -> list[dict[str, Any]]:
    conn = get_connection()
    if content_type:
        rows = conn.execute(
            "SELECT * FROM parent_content WHERE content_type = ? ORDER BY id DESC",
            (content_type,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM parent_content ORDER BY id DESC"
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def count_results_by_level(child_id: int = 1) -> dict[int, int]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT level_id, COUNT(*) AS n
        FROM exercise_results
        WHERE child_id = ?
        GROUP BY level_id
        """,
        (child_id,),
    ).fetchall()
    conn.close()
    return {int(r["level_id"]): int(r["n"]) for r in rows}


def blend_stats(lesson_key: str, child_id: int = 1) -> dict[str, int]:
    conn = get_connection()
    row = conn.execute(
        """
        SELECT COUNT(*) AS n,
               COALESCE(SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END), 0) AS ok
        FROM exercise_results
        WHERE child_id = ? AND item_key LIKE ?
        """,
        (child_id, f"blend:{lesson_key}:%"),
    ).fetchone()
    conn.close()
    return {"total": int(row["n"] or 0), "correct": int(row["ok"] or 0)}


def get_level_accuracy(level_id: int, child_id: int = 1, recent: int = 20) -> float:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT is_correct FROM exercise_results
        WHERE child_id = ? AND level_id = ?
        ORDER BY id DESC
        LIMIT ?
        """,
        (child_id, level_id, recent),
    ).fetchall()
    conn.close()
    if not rows:
        return 0.0
    return sum(r["is_correct"] for r in rows) / len(rows)
