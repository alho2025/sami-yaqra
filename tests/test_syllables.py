"""قواعد التقطيع وإعادة التركيب."""

from __future__ import annotations

import unittest

from syllables import LESSONS, analyze, spoken_parts


def pipes(word: str) -> str:
    return "|".join(spoken_parts(word))


class SyllableRulesTest(unittest.TestCase):
    def test_voweled_letter(self) -> None:
        self.assertEqual(pipes("كَتَبَ"), "كَ|تَ|بَ")
        self.assertEqual(pipes("بَقَرَةٌ"), "بَ|قَ|رَ|ةٌ")

    def test_sukun_joins(self) -> None:
        self.assertEqual(pipes("بُرْجٌ"), "بُرْ|جٌ")
        self.assertEqual(pipes("حَوْضٌ"), "حَوْ|ضٌ")
        self.assertEqual(pipes("قَصْرٌ"), "قَصْ|رٌ")

    def test_madd_joins_previous_only(self) -> None:
        self.assertEqual(pipes("يَقُولُ"), "يَ|قُو|لُ")
        self.assertEqual(pipes("عَادِلٌ"), "عَا|دِ|لٌ")
        self.assertEqual(pipes("حَدِيقَةٌ"), "حَ|دِي|قَ|ةٌ")

    def test_shadda_splits(self) -> None:
        self.assertEqual(pipes("أُمِّي"), "أُمْ|مِي")
        self.assertEqual(pipes("عُمَّالٌ"), "عُمْ|مَا|لٌ")

    def test_lunar_lam(self) -> None:
        self.assertEqual(pipes("الْقَمَرُ"), "الْ|قَ|مَ|رُ")
        self.assertEqual(pipes("الْمَدْرَسَةُ"), "الْ|مَدْ|رَ|سَ|ةُ")

    def test_solar_lam_silent(self) -> None:
        self.assertEqual(pipes("الشَّمْسُ"), "اشْ|شَمْ|سُ")
        found = analyze("الشَّمْسُ")
        self.assertTrue(found.syllables[0].glyphs[1].silent)
        self.assertEqual(found.syllables[0].glyphs[1].text[0], "ل")

    def test_tanween_is_closed(self) -> None:
        self.assertEqual(pipes("بُيُوتٌ"), "بُ|يُو|تٌ")
        self.assertEqual(analyze("بُيُوتٌ").syllables[-1].hint, "تُنْ")
        self.assertEqual(pipes("تِلْمِيذٌ"), "تِلْ|مِي|ذٌ")
        self.assertEqual(analyze("بَقَرَةٌ").syllables[-1].hint, "تُنْ")

    def test_alif_layyina(self) -> None:
        self.assertEqual(pipes("عَلَى"), "عَ|لَى")
        self.assertEqual(pipes("جَرَى"), "جَ|رَى")
        self.assertEqual(pipes("عَصَا"), "عَ|صَا")

    def test_owner_words(self) -> None:
        self.assertEqual(pipes("مُهَنْدِسُونَ"), "مُ|هَنْ|دِ|سُو|نَ")
        self.assertEqual(pipes("عُصْفُورٌ"), "عُصْ|فُو|رٌ")
        self.assertEqual(pipes("الْبُسْتَانُ"), "الْ|بُسْ|تَا|نُ")
        self.assertEqual(pipes("الصَّحْرَاءُ"), "اصْ|صَحْ|رَا|ءُ")

    def test_every_lesson_word_recombines(self) -> None:
        for lesson in LESSONS:
            for word in lesson["words"]:
                found = analyze(word)
                self.assertEqual(found.recombine(), word, word)
                self.assertGreaterEqual(len(found.spoken), 1)
                self.assertTrue(all(part for part in found.spoken), word)


if __name__ == "__main__":
    unittest.main()
