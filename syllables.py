"""تقطيع صوتي وفق قواعد المدرسة الابتدائية الجزائرية.

كل حرف متحرّك مقطع، ويلحق به: الساكن، وحرف المد، ونصف الشدة الساكن،
ولام التعريف. الشدة تُفكّ إلى ساكن ثم متحرّك. اللام الشمسية تُرسم ولا تُنطق.
التنوين نون ساكنة منطوقة غير مكتوبة. الألف اللينة مدّ يلحق بما قبله.

«يَقُولُ» تُقطع يَ|قُو|لُ و«الْمَدْرَسَةُ» تُقطع الْ|مَدْ|رَ|سَ|ةُ
لأن الحرف المتحرك الذي بعد المد أو التاء المربوطة مقطع مستقل،
كما في بُ|يُو|تٌ و حَ|دِي|قَ|ةٌ.
"""

from __future__ import annotations

import html
from dataclasses import dataclass, field

FATHA = "\u064e"
DAMMA = "\u064f"
KASRA = "\u0650"
SUKUN = "\u0652"
SHADDA = "\u0651"
TANWEEN_FATH = "\u064b"
TANWEEN_DAMM = "\u064c"
TANWEEN_KASR = "\u064d"
TATWEEL = "\u0640"

SHORT_VOWELS = {FATHA, DAMMA, KASRA}
TANWEENS = {TANWEEN_FATH, TANWEEN_DAMM, TANWEEN_KASR}
VOWEL_MARKS = SHORT_VOWELS | TANWEENS | {SUKUN, SHADDA}
TANWEEN_TO_SHORT = {
    TANWEEN_FATH: FATHA,
    TANWEEN_DAMM: DAMMA,
    TANWEEN_KASR: KASRA,
}

ALEF_CHARS = set("اأإآٱ")
WASL_ALEF = set("اٱأإ")
SOLAR = set("تثدذرزسشصضطظلن")

# دروس التقطيع بالترتيب. كل درس يضيف ظاهرة واحدة.
LESSONS: list[dict] = [
    {
        "id": 1,
        "key": "voweled",
        "name": "الحرف المتحرّك",
        "explain": "الحرف الذي عليه فتحة أو ضمة أو كسرة مقطعٌ وحده.",
        "words": ["كَتَبَ", "قَرَأَ", "دَرَسَ", "سَمِعَ", "وَلَدُ", "بَقَرَةُ"],
    },
    {
        "id": 2,
        "key": "sukun",
        "name": "السكون",
        "explain": "الحرف الساكن يلحق بالحرف المتحرّك الذي قبله.",
        "words": ["بُرْجُ", "حَوْضُ", "قَصْرُ", "قَلْبُ", "شَمْسُ", "مَدْرَسَةُ"],
    },
    {
        "id": 3,
        "key": "madd",
        "name": "المد",
        "explain": "الألف والواو والياء المديّة تلحق بالحرف الذي قبلها.",
        "words": ["يَقُولُ", "عَادِلُ", "حَدِيقَةُ", "بَابُ", "نُورُ", "كِتَابُ"],
    },
    {
        "id": 4,
        "key": "shadda",
        "name": "الشدة",
        "explain": "الشدة حرفان: الأول ساكن يلحق بما قبله، والثاني متحرّك.",
        "words": ["أُمِّي", "عُمَّالُ", "قِطَّةُ", "شَدَّةُ", "حَقُّ", "مُدَرِّسُ"],
    },
    {
        "id": 5,
        "key": "lunar",
        "name": "اللام القمرية",
        "explain": "همزة الوصل واللام الساكنة مقطع واحد: الْ.",
        "words": ["الْقَمَرُ", "الْمَدْرَسَةُ", "الْبُسْتَانُ", "الْوَلَدُ", "الْكِتَابُ", "الْبَابُ"],
    },
    {
        "id": 6,
        "key": "solar",
        "name": "اللام الشمسية",
        "explain": "اللام الشمسية تُكتب ولا تُنطق، والحرف الذي بعدها مشدّد.",
        "words": ["الشَّمْسُ", "الصَّحْرَاءُ", "الدَّرْسُ", "النُّورُ", "الرَّجُلُ", "التِّلْمِيذُ"],
    },
    {
        "id": 7,
        "key": "tanween",
        "name": "التنوين",
        "explain": "التنوين نون ساكنة ننطقها ولا نكتبها، فيصير الحرف مقطعًا مُغلقًا.",
        "words": ["بُيُوتٌ", "تِلْمِيذٌ", "بَقَرَةٌ", "كِتَابًا", "وَلَدٌ", "مَدْرَسَةٌ"],
    },
    {
        "id": 8,
        "key": "layyina",
        "name": "الألف الليّنة",
        "explain": "الألف المقصورة والألف في آخر الكلمة مدّ يلحق بما قبله.",
        "words": ["عَلَى", "جَرَى", "مَشَى", "عَصَا", "مَرْمَى", "مُصْطَفَى"],
    },
    {
        "id": 9,
        "key": "mixed",
        "name": "مراجعة",
        "explain": "نقرأ الكلمة مقطعًا مقطعًا ثم نجمعها.",
        "words": ["مُهَنْدِسُونَ", "عُصْفُورٌ", "الْبُسْتَانُ", "الصَّحْرَاءُ", "يَقُولُ", "عَلَى"],
    },
]


@dataclass
class Token:
    base: str
    marks: str
    orth: str
    vowel: str | None = None
    sukun: bool = False
    shadda: bool = False
    tanween: str | None = None
    silent: bool = False
    echo: bool = False
    madd: bool = False


@dataclass
class Glyph:
    text: str
    silent: bool = False


@dataclass
class Syllable:
    glyphs: list[Glyph] = field(default_factory=list)
    orth: str = ""
    hint: str = ""

    @property
    def spoken(self) -> str:
        return "".join(g.text for g in self.glyphs if not g.silent)


@dataclass
class Analysis:
    word: str
    tokens: list[Token]
    syllables: list[Syllable]

    @property
    def spoken(self) -> list[str]:
        return [s.spoken for s in self.syllables]

    def recombine(self) -> str:
        return "".join(s.orth for s in self.syllables)


def _is_mark(ch: str) -> bool:
    return ch in VOWEL_MARKS or ch == TATWEEL


def _vowel_of(marks: str) -> tuple[str | None, str | None, bool, bool]:
    tanween = next((m for m in marks if m in TANWEENS), None)
    sukun = SUKUN in marks
    shadda = SHADDA in marks
    if tanween:
        return TANWEEN_TO_SHORT[tanween], tanween, False, shadda
    for m in (FATHA, DAMMA, KASRA):
        if m in marks:
            return m, None, False, shadda
    if sukun:
        return None, None, True, shadda
    return None, None, False, shadda


def tokenize(word: str) -> list[Token]:
    tokens: list[Token] = []
    i = 0
    while i < len(word):
        ch = word[i]
        if _is_mark(ch):
            i += 1
            continue
        j = i + 1
        marks: list[str] = []
        while j < len(word) and _is_mark(word[j]):
            if word[j] != TATWEEL:
                marks.append(word[j])
            j += 1
        mark_s = "".join(marks)
        vowel, tanween, sukun, shadda = _vowel_of(mark_s)
        if ch == "آ" and vowel is None:
            vowel = FATHA
        tokens.append(
            Token(
                base=ch,
                marks=mark_s,
                orth=word[i:j],
                vowel=vowel,
                sukun=sukun,
                shadda=shadda,
                tanween=tanween,
            )
        )
        i = j
    return tokens


def _mark_article(tokens: list[Token]) -> None:
    if len(tokens) < 2:
        return
    if tokens[0].base not in WASL_ALEF or tokens[0].vowel:
        return
    lam = tokens[1]
    if lam.base != "ل" or lam.vowel:
        return
    lam.sukun = True
    solar = (
        len(tokens) >= 3
        and tokens[2].base in SOLAR
        and tokens[2].shadda
    )
    if solar:
        lam.silent = True


def _expand_shadda(tokens: list[Token]) -> list[Token]:
    out: list[Token] = []
    for tok in tokens:
        if tok.shadda:
            out.append(
                Token(
                    base=tok.base,
                    marks=SUKUN,
                    orth="",
                    sukun=True,
                    echo=True,
                )
            )
            kept = tok.marks.replace(SHADDA, "")
            out.append(
                Token(
                    base=tok.base,
                    marks=kept,
                    orth=tok.orth,
                    vowel=tok.vowel,
                    sukun=False,
                    shadda=False,
                    tanween=tok.tanween,
                    silent=tok.silent,
                )
            )
        else:
            out.append(tok)
    return out


def _prev_sound(tokens: list[Token], index: int) -> Token | None:
    j = index - 1
    while j >= 0 and tokens[j].silent:
        j -= 1
    return tokens[j] if j >= 0 else None


def _mark_madd(tokens: list[Token]) -> None:
    for i, tok in enumerate(tokens):
        if tok.vowel or tok.sukun or tok.echo or tok.silent:
            continue
        prev = _prev_sound(tokens, i)
        if prev is None:
            continue
        if tok.base == "ا" and prev.tanween == TANWEEN_FATH:
            tok.silent = True
            continue
        if tok.base == "ى":
            tok.madd = True
            continue
        if tok.base == "ا" and prev.vowel == FATHA and not prev.tanween:
            tok.madd = True
        elif tok.base == "و" and prev.vowel == DAMMA and not prev.tanween:
            tok.madd = True
        elif tok.base == "ي" and prev.vowel == KASRA and not prev.tanween:
            tok.madd = True


def _spoken_marks(tok: Token) -> str:
    if tok.echo:
        return SUKUN
    if tok.tanween:
        return tok.tanween
    if tok.sukun:
        return SUKUN
    return tok.vowel or ""


def _hint_for(tokens: list[Token]) -> str:
    for tok in tokens:
        if not tok.tanween:
            continue
        base = "ت" if tok.base == "ة" else tok.base
        return f"{base}{TANWEEN_TO_SHORT[tok.tanween]}نْ"
    return ""


def _attaches(tok: Token) -> bool:
    return tok.sukun or tok.echo or tok.madd or tok.silent


def analyze(word: str) -> Analysis:
    raw = tokenize(word)
    _mark_article(raw)
    tokens = _expand_shadda(raw)
    _mark_madd(tokens)
    syllables: list[Syllable] = []
    i = 0
    while i < len(tokens):
        group = [tokens[i]]
        i += 1
        while i < len(tokens) and _attaches(tokens[i]):
            group.append(tokens[i])
            i += 1
        glyphs: list[Glyph] = []
        for tok in group:
            if tok.silent and not tok.orth and not tok.base:
                continue
            text = tok.base + _spoken_marks(tok)
            glyphs.append(Glyph(text=text, silent=tok.silent))
        syllables.append(
            Syllable(
                glyphs=glyphs,
                orth="".join(tok.orth for tok in group),
                hint=_hint_for(group),
            )
        )
    return Analysis(word=word, tokens=tokens, syllables=syllables)


def spoken_parts(word: str) -> list[str]:
    return analyze(word).spoken


def recombine(word: str) -> str:
    return analyze(word).recombine()


def lesson_by_id(lesson_id: int) -> dict:
    for lesson in LESSONS:
        if lesson["id"] == lesson_id:
            return lesson
    return LESSONS[0]


def lesson_by_key(key: str) -> dict | None:
    for lesson in LESSONS:
        if lesson["key"] == key:
            return lesson
    return None


def words_up_to(lesson_id: int) -> list[str]:
    pool: list[str] = []
    for lesson in LESSONS:
        if lesson["id"] <= lesson_id and lesson["id"] < 9:
            pool.extend(lesson["words"])
    return pool or LESSONS[0]["words"]


def syllable_html(syl: Syllable, active: bool = False) -> str:
    parts: list[str] = []
    for glyph in syl.glyphs:
        cls = "silent" if glyph.silent else "spoken"
        parts.append(f'<span class="{cls}">{html.escape(glyph.text)}</span>')
    hint = ""
    if syl.hint:
        hint = f'<span class="syl-hint">{html.escape(syl.hint)}</span>'
    cls = "syl-card active" if active else "syl-card"
    return f'<div class="{cls}">{"".join(parts)}{hint}</div>'


def row_html(word: str, active: int | None = None) -> str:
    parts = [
        syllable_html(syl, active is not None and i == active)
        for i, syl in enumerate(analyze(word).syllables)
    ]
    return f'<div class="syl-row">{"".join(parts)}</div>'


def word_html(word: str) -> str:
    found = analyze(word)
    chunks: list[str] = []
    for tok in found.tokens:
        if not tok.orth:
            continue
        piece = html.escape(tok.orth)
        if tok.silent:
            chunks.append(f'<span class="silent">{piece}</span>')
        else:
            chunks.append(piece)
    return f'<div class="joined-word">{"".join(chunks)}</div>'
