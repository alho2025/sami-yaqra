"""ربط الرسوم بالكلمات المشكّلة والشخصيات."""

from __future__ import annotations

import unittest

import illustrations


class IllustrationMapTest(unittest.TestCase):
    def test_word_matches_with_or_without_case_ending(self) -> None:
        self.assertIsNotNone(illustrations.word_image("قِطَّةُ"))
        self.assertIsNotNone(illustrations.word_image("قِطَّةً"))
        self.assertIsNotNone(illustrations.word_image("بَابُ"))
        self.assertIsNotNone(illustrations.word_image("مَدْرَسَةُ"))
        self.assertIsNone(illustrations.word_image("وَرْدُ"))
        self.assertIsNone(illustrations.word_image("فِي الصَّبَاحِ اسْتَيْقَظَ سَامِي مُبَكِّرًا."))

    def test_companions_and_badges(self) -> None:
        idle = illustrations.companion_image("قطة", happy=False)
        happy = illustrations.companion_image("قطة", happy=True)
        self.assertIsNotNone(idle)
        self.assertNotEqual(idle, happy)
        self.assertIsNone(illustrations.companion_image("أسد"))
        self.assertIsNotNone(illustrations.badge_image("letters_hero"))
        self.assertIsNotNone(illustrations.badge_image("madd_hero"))
        self.assertIsNone(illustrations.badge_image("sentence_hero"))


if __name__ == "__main__":
    unittest.main()
