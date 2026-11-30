"""كل كلمة يقرؤها الطفل مشكّلة، والمقاطع تُعاد إلى الكلمة الأصلية."""

from __future__ import annotations

import json
import random
import unittest
from pathlib import Path

import database as db
import exercises
from curriculum import ASSESSMENT_BLUEPRINT, COMPANIONS, LEVELS, POSITIVE_FEEDBACK, SESSION_PLAN
from syllables import LESSONS, analyze, spoken_parts
from tashkeel_check import CHILD_UI, problems_in_text

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SKIP_KEYS = {"id", "key", "page", "icon", "badge_key", "letters", "forms", "letter", "symbol", "emoji", "type", "level", "word_count"}


def _walk(obj, path: str, found: list[tuple[str, str]]) -> None:
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in SKIP_KEYS:
                continue
            _walk(value, f"{path}.{key}", found)
    elif isinstance(obj, list):
        for index, value in enumerate(obj):
            _walk(value, f"{path}[{index}]", found)
    elif isinstance(obj, str):
        for problem in problems_in_text(obj):
            found.append((path, problem))


class TashkeelTest(unittest.TestCase):
    def test_child_facing_data_is_vocalized(self) -> None:
        found: list[tuple[str, str]] = []
        for name in ("words.json", "letters.json", "texts.json"):
            _walk(json.loads((DATA / name).read_text(encoding="utf-8")), name, found)
        for lesson in LESSONS:
            _walk(
                {"name": lesson["name"], "explain": lesson["explain"], "words": lesson["words"]},
                f"syllables.{lesson['key']}",
                found,
            )
        for level in LEVELS:
            _walk(
                {
                    "name": level["name"],
                    "goal": level["goal"],
                    "child_explain": level["child_explain"],
                    "badge": level["badge"],
                },
                f"level.{level['id']}",
                found,
            )
        _walk([block["title"] for block in SESSION_PLAN], "plan", found)
        _walk([section["title"] for section in ASSESSMENT_BLUEPRINT], "assessment", found)
        _walk(POSITIVE_FEEDBACK, "feedback", found)
        _walk([item["cheer"] for item in COMPANIONS.values()], "cheer", found)
        _walk(CHILD_UI, "ui", found)
        db.init_db()
        _ok, gate = __import__("progress").can_advance(1)
        _walk(gate, "gate", found)
        random.seed(7)
        for kind, maker in exercises.GENERATORS.items():
            for _ in range(4):
                made = maker()
                _walk(
                    {
                        "prompt": made.get("prompt", ""),
                        "display": made.get("display", ""),
                        "options": made.get("options") or [],
                        "answer": made.get("answer") or "",
                        "tip": made.get("tip") or "",
                        "explain": made.get("explain_correct") or "",
                        "help": made.get("help_text") or "",
                    },
                    kind,
                    found,
                )
        self.assertEqual(found, [], "\n".join(f"{path}: {problem}" for path, problem in found[:40]))

    def test_vocabulary_recombines(self) -> None:
        words = json.loads((DATA / "words.json").read_text(encoding="utf-8"))
        for key in ("one_syllable", "two_syllables", "three_syllables"):
            for item in words[key]:
                word = item["word"]
                self.assertEqual(analyze(word).recombine(), word, word)
                self.assertEqual(item["syllables"], spoken_parts(word), word)
        for lesson in LESSONS:
            for word in lesson["words"]:
                self.assertEqual(analyze(word).recombine(), word, word)


if __name__ == "__main__":
    unittest.main()
