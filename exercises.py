"""مولّد التمارين والتحقق والتغذية الراجعة الفورية."""

from __future__ import annotations

import random
from typing import Any

from curriculum import LETTERS, TEXTS, WORDS, feedback_message


def _choice_shuffle(options: list[str], answer: str) -> list[str]:
    opts = list(dict.fromkeys(options))
    if answer not in opts:
        opts.append(answer)
    random.shuffle(opts)
    return opts


def make_similar_letter_pick(pair: dict | None = None) -> dict[str, Any]:
    pair = pair or random.choice(LETTERS["similar_pairs"])
    word_item = random.choice(pair["words"])
    target = word_item["target"]
    return {
        "id": f"slp_{pair['id']}_{word_item['word']}",
        "type": "similar_letter_pick",
        "prompt": f"مَا الْحَرْفُ الْأَوَّلُ فِي كَلِمَةِ: {word_item['word']}؟",
        "display": word_item["word"],
        "options": pair["letters"],
        "answer": target,
        "tip": pair["child_tip"],
        "hint": word_item.get("hint", ""),
        "pair_id": pair["id"],
        "item_key": f"{pair['id']}:{word_item['word']}",
        "explain_correct": f"الصَّحِيحُ هُوَ «{target}». {pair['child_tip']}",
    }


def make_similar_word_pick(pair: dict | None = None) -> dict[str, Any]:
    pair = pair or random.choice(LETTERS["similar_pairs"])
    word_item = random.choice(pair["words"])
    target_letter = word_item["target"]
    # كلمات تبدأ بحروف المجموعة
    candidates = [w for w in pair["words"]]
    random.shuffle(candidates)
    options = [c["word"] for c in candidates[:3]]
    if word_item["word"] not in options:
        options[0] = word_item["word"]
    random.shuffle(options)
    return {
        "id": f"swp_{pair['id']}_{word_item['word']}",
        "type": "similar_word_pick",
        "prompt": f"اِخْتَرِ الْكَلِمَةَ الَّتِي فِيهَا حَرْفُ «{target_letter}» فِي الْبِدَايَةِ:",
        "display": "  /  ".join(pair["letters"]),
        "options": options,
        "answer": word_item["word"],
        "tip": pair["child_tip"],
        "item_key": f"word:{word_item['word']}",
        "explain_correct": f"«{word_item['word']}» تَبْدَأُ بِـ «{target_letter}». {word_item.get('hint', '')}",
    }


def make_visual_spot(pair: dict | None = None) -> dict[str, Any]:
    pair = pair or random.choice(LETTERS["similar_pairs"])
    letter = random.choice(pair["letters"])
    return {
        "id": f"vs_{pair['id']}_{letter}",
        "type": "visual_spot",
        "prompt": f"أَيْنَ نُقْطَةُ حَرْفِ «{letter}»؟",
        "display": letter,
        "options": ["تَحْتَ", "فَوْقَ", "فِي الْوَسَطِ", "بِلَا نُقْطَةٍ"],
        "answer": _letter_dot_place(letter),
        "tip": pair["child_tip"],
        "item_key": f"visual:{letter}",
        "explain_correct": f"حَرْفُ «{letter}»: {_letter_dot_place(letter)}. {pair['child_tip']}",
    }


def _letter_dot_place(letter: str) -> str:
    under = {"ب"}
    above = {"ت", "ث", "خ", "ذ", "ز", "ش", "ض", "ظ", "غ", "ف", "ق", "ن"}
    middle = {"ج"}
    if letter in under:
        return "تَحْتَ"
    if letter in above:
        return "فَوْقَ"
    if letter in middle:
        return "فِي الْوَسَطِ"
    return "بِلَا نُقْطَةٍ"


def make_haraka_identify() -> dict[str, Any]:
    samples = [
        ("بَ", "فَتْحَةٌ", "َ"),
        ("بُ", "ضَمَّةٌ", "ُ"),
        ("بِ", "كَسْرَةٌ", "ِ"),
        ("بْ", "سُكُونٌ", "ْ"),
        ("كَ", "فَتْحَةٌ", "َ"),
        ("كُ", "ضَمَّةٌ", "ُ"),
        ("كِ", "كَسْرَةٌ", "ِ"),
        ("كْ", "سُكُونٌ", "ْ"),
        ("مَ", "فَتْحَةٌ", "َ"),
        ("مُ", "ضَمَّةٌ", "ُ"),
        ("مِ", "كَسْرَةٌ", "ِ"),
        ("سَ", "فَتْحَةٌ", "َ"),
        ("سُ", "ضَمَّةٌ", "ُ"),
        ("سِ", "كَسْرَةٌ", "ِ"),
    ]
    display, answer, _ = random.choice(samples)
    tip = next(d["child_tip"] for d in LETTERS["diacritics"] if d["name"] == answer)
    return {
        "id": f"hi_{display}",
        "type": "haraka_identify",
        "prompt": "مَا اسْمُ هَذِهِ الْحَرَكَةِ؟",
        "display": display,
        "options": ["فَتْحَةٌ", "ضَمَّةٌ", "كَسْرَةٌ", "سُكُونٌ"],
        "answer": answer,
        "tip": tip,
        "item_key": f"haraka:{display}",
        "explain_correct": f"«{display}» حَرَكَتُهَا {answer}. {tip}",
        "read_aloud": True,
    }


def make_haraka_compare() -> dict[str, Any]:
    item = random.choice(WORDS["diacritic_compare"])
    return {
        "id": f"hc_{item['id']}",
        "type": "haraka_compare",
        "prompt": item["question"],
        "display": "  ↔  ".join(item["words"]),
        "options": item["words"],
        "answer": item["answer"],
        "tip": item["tip"],
        "item_key": f"compare:{item['id']}",
        "explain_correct": f"الْإِجَابَةُ «{item['answer']}». {item['tip']}",
        "read_aloud": True,
    }


def make_read_aloud_prompt() -> dict[str, Any]:
    pool = WORDS["one_syllable"] + WORDS["two_syllables"][:8]
    w = random.choice(pool)
    return {
        "id": f"ra_{w['id']}",
        "type": "read_aloud_prompt",
        "prompt": "اِقْرَأِ الْكَلِمَةَ بِصَوْتٍ عَالٍ مَعَ وَلِيِّ الْأَمْرِ، ثُمَّ اضْغَطْ «قَرَأْتُهَا».",
        "display": w["word"],
        "options": ["قَرَأْتُهَا", "أُرِيدُ الْمُسَاعَدَةَ"],
        "answer": "قَرَأْتُهَا",
        "tip": f"مَعْنَاهَا: {w['meaning']}",
        "item_key": f"read:{w['word']}",
        "explain_correct": f"أَحْسَنْتَ قِرَاءَةَ «{w['word']}»! {w['emoji']}",
        "soft": True,
        "help_text": f"اِقْرَأْ بِبُطْءٍ: {' - '.join(w['syllables'])}",
    }


def make_madd_compare() -> dict[str, Any]:
    item = random.choice(WORDS["madd_compare"])
    ask_long = random.choice([True, False])
    if ask_long:
        prompt = "أَيُّ كَلِمَةٍ فِيهَا مَدٌّ طَوِيلٌ؟"
        answer = item["long"]
    else:
        prompt = "أَيُّ كَلِمَةٍ صَوْتُهَا قَصِيرٌ؟"
        answer = item["short"]
    return {
        "id": f"mc_{item['id']}_{'L' if ask_long else 'S'}",
        "type": "madd_compare",
        "prompt": prompt,
        "display": f"{item['short']}   /   {item['long']}",
        "options": [item["short"], item["long"]],
        "answer": answer,
        "tip": item["tip"],
        "item_key": f"madd:{item['id']}",
        "explain_correct": f"الصَّحِيحُ «{answer}». {item['tip']}",
    }


def make_madd_pick_long() -> dict[str, Any]:
    item = random.choice(WORDS["madd_compare"])
    distractors = [m["short"] for m in random.sample(WORDS["madd_compare"], 3)]
    options = _choice_shuffle(distractors + [item["long"]], item["long"])
    return {
        "id": f"mpl_{item['id']}",
        "type": "madd_pick_long",
        "prompt": f"اِخْتَرِ الْكَلِمَةَ الْمَمْدُودَةَ بِحَرْفِ «{item['madd']}»:",
        "display": item["madd"],
        "options": options[:3] if item["long"] in options[:3] else options[:2] + [item["long"]],
        "answer": item["long"],
        "tip": item["tip"],
        "item_key": f"madd_long:{item['long']}",
        "explain_correct": f"«{item['long']}» فِيهَا مَدٌّ. {item['tip']}",
    }


def make_madd_pick_short() -> dict[str, Any]:
    item = random.choice(WORDS["madd_compare"])
    return {
        "id": f"mps_{item['id']}",
        "type": "madd_pick_short",
        "prompt": "اِخْتَرِ الْكَلِمَةَ الْقَصِيرَةَ:",
        "display": f"{item['short']} ↔ {item['long']}",
        "options": [item["short"], item["long"]],
        "answer": item["short"],
        "tip": item["tip"],
        "item_key": f"madd_short:{item['short']}",
        "explain_correct": f"«{item['short']}» قَصِيرَةٌ. «{item['long']}» مَمْدُودَةٌ.",
    }


def make_sukun_spot() -> dict[str, Any]:
    items = [x for x in WORDS["sukun_shadda"] if x["focus"] == "سُكُونٌ"]
    item = random.choice(items)
    return {
        "id": f"suk_{item['id']}",
        "type": "sukun_spot",
        "prompt": "أَيْنَ السُّكُونُ فِي هَذِهِ الْكَلِمَةِ؟",
        "display": item["word"],
        "options": [item["spot"], "لَا يُوجَدُ سُكُونٌ", "الشَّدَّةُ فَقَطْ"],
        "answer": item["spot"],
        "tip": item["tip"],
        "item_key": f"sukun:{item['word']}",
        "explain_correct": f"السُّكُونُ عِنْدَ «{item['spot']}». {item['tip']}",
    }


def make_shadda_spot() -> dict[str, Any]:
    items = [x for x in WORDS["sukun_shadda"] if x["focus"] == "شَدَّةٌ"]
    item = random.choice(items)
    return {
        "id": f"sh_{item['id']}",
        "type": "shadda_spot",
        "prompt": "أَيْنَ الشَّدَّةُ فِي هَذِهِ الْكَلِمَةِ؟",
        "display": item["word"],
        "options": [item["spot"], "لَا تُوجَدُ شَدَّةٌ", "سُكُونٌ فَقَطْ"],
        "answer": item["spot"],
        "tip": item["tip"],
        "item_key": f"shadda:{item['word']}",
        "explain_correct": f"الشَّدَّةُ عِنْدَ «{item['spot']}». {item['tip']}",
    }


def make_sukun_shadda_read() -> dict[str, Any]:
    item = random.choice(WORDS["sukun_shadda"])
    return {
        "id": f"ssr_{item['id']}",
        "type": "sukun_shadda_read",
        "prompt": f"اِقْرَأِ الْكَلِمَةَ وَانْتَبِهْ إِلَى {item['focus']}:",
        "display": item["word"],
        "options": ["قَرَأْتُهَا بِوُضُوحٍ", "أُرِيدُ سَمَاعَ التَّلْمِيحِ"],
        "answer": "قَرَأْتُهَا بِوُضُوحٍ",
        "tip": item["tip"],
        "item_key": f"ssread:{item['word']}",
        "explain_correct": f"رَائِعٌ! {item['tip']}",
        "soft": True,
        "help_text": item["tip"],
    }


def make_syllable_split() -> dict[str, Any]:
    pool = WORDS["one_syllable"] + WORDS["two_syllables"] + WORDS["three_syllables"]
    w = random.choice(pool)
    correct = " - ".join(w["syllables"])
    wrong1 = "".join(w["syllables"])
    wrong2 = " - ".join(reversed(w["syllables"]))
    options = _choice_shuffle([correct, wrong1, wrong2], correct)
    return {
        "id": f"syl_{w['id']}",
        "type": "syllable_split",
        "prompt": "كَيْفَ نُقَسِّمُ هَذِهِ الْكَلِمَةَ إِلَى مَقَاطِعَ؟",
        "display": w["word"],
        "options": options,
        "answer": correct,
        "tip": f"مَعْنَاهَا: {w['meaning']}",
        "item_key": f"syl:{w['word']}",
        "explain_correct": f"الْمَقَاطِعُ: {correct}",
    }


def make_word_meaning() -> dict[str, Any]:
    pool = WORDS["one_syllable"] + WORDS["two_syllables"] + WORDS["three_syllables"]
    w = random.choice(pool)
    others = random.sample([x for x in pool if x["id"] != w["id"]], 3)
    options = _choice_shuffle([w["meaning"]] + [o["meaning"] for o in others], w["meaning"])
    return {
        "id": f"wm_{w['id']}",
        "type": "word_meaning",
        "prompt": f"مَاذَا تَعْنِي كَلِمَةُ «{w['word']}»؟",
        "display": f"{w['emoji']}  {w['word']}",
        "options": options[:4],
        "answer": w["meaning"],
        "tip": f"الْمَقَاطِعُ: {' - '.join(w['syllables'])}",
        "item_key": f"meaning:{w['word']}",
        "explain_correct": f"«{w['word']}» تَعْنِي: {w['meaning']} {w['emoji']}",
    }


def make_word_build() -> dict[str, Any]:
    pool = WORDS["one_syllable"][:12]
    w = random.choice(pool)
    letters = list(w.get("letters") or [])
    scrambled = letters[:]
    random.shuffle(scrambled)
    if scrambled == letters and len(letters) > 1:
        scrambled[0], scrambled[-1] = scrambled[-1], scrambled[0]
    others = [item["word"] for item in pool if item["id"] != w["id"]]
    random.shuffle(others)
    return {
        "id": f"wb_{w['id']}",
        "type": "word_build",
        "prompt": "رَتِّبِ الْحُرُوفَ لِتَكُونَ الْكَلِمَةُ الصَّحِيحَةُ:",
        "display": "  ".join(scrambled),
        "options": _choice_shuffle([w["word"], others[0], others[1]], w["word"]),
        "answer": w["word"],
        "tip": f"{w['emoji']} {w['meaning']}",
        "item_key": f"build:{w['word']}",
        "explain_correct": f"الْكَلِمَةُ هِيَ «{w['word']}».",
    }


def make_sentence_read() -> dict[str, Any]:
    s = random.choice(TEXTS["sentences"])
    return {
        "id": f"sr_{s['id']}",
        "type": "sentence_read",
        "prompt": "اِقْرَأِ الْجُمْلَةَ مَعَ وَلِيِّ الْأَمْرِ ثُمَّ أَكِّدْ:",
        "display": s["text"],
        "options": ["قَرَأْتُهَا", "أُرِيدُ إِعَادَتَهَا بِبُطْءٍ"],
        "answer": "قَرَأْتُهَا",
        "tip": "اِقْرَأْ كَلِمَةً كَلِمَةً، لَا تُخَمِّنْ.",
        "item_key": f"sent:{s['id']}",
        "explain_correct": "قِرَاءَةٌ مُمْتَازَةٌ!",
        "soft": True,
        "sentence_id": s["id"],
        "help_text": "ضَعْ إِصْبَعَكَ تَحْتَ كُلِّ كَلِمَةٍ وَأَنْتَ تَقْرَأُ.",
    }


def make_sentence_comprehension(sentence: dict | None = None) -> dict[str, Any]:
    s = sentence or random.choice(TEXTS["sentences"])
    q = random.choice(s["comprehension"])
    return {
        "id": f"sc_{s['id']}_{q['q'][:8]}",
        "type": "sentence_comprehension",
        "prompt": q["q"],
        "display": s["text"],
        "options": q["options"],
        "answer": q["answer"],
        "tip": "أَعِدْ قِرَاءَةَ الْجُمْلَةِ بِهُدُوءٍ.",
        "item_key": f"scomp:{s['id']}",
        "explain_correct": f"نَعَمْ! الْإِجَابَةُ «{q['answer']}».",
    }


def make_sentence_order() -> dict[str, Any]:
    s = random.choice(TEXTS["sentences"])
    words = s["text"].replace(".", "").split()
    if len(words) < 3:
        return make_sentence_comprehension(s)
    shuffled = words[:]
    random.shuffle(shuffled)
    correct = " ".join(words)
    wrong = " ".join(shuffled)
    if wrong == correct:
        shuffled[0], shuffled[-1] = shuffled[-1], shuffled[0]
        wrong = " ".join(shuffled)
    return {
        "id": f"so_{s['id']}",
        "type": "sentence_order",
        "prompt": "أَيُّ تَرْتِيبٍ لِلْجُمْلَةِ صَحِيحٌ؟",
        "display": " / ".join(shuffled),
        "options": [correct, wrong],
        "answer": correct,
        "tip": "اِبْدَأْ بِالْفِعْلِ أَوْ بِالِاسْمِ كَمَا فِي الْجُمْلَةِ الْأَصْلِيَّةِ.",
        "item_key": f"order:{s['id']}",
        "explain_correct": f"الْجُمْلَةُ الصَّحِيحَةُ: {correct}",
    }


def make_anti_guess() -> dict[str, Any]:
    """تمرين ضد التخمين: كلمة مشابهة بصريًا."""
    pairs = [
        ("ثَعْلَبُ", "تَعْلَبُ", "ثَعْلَبُ"),
        ("شَمْسُ", "سَمْسُ", "شَمْسُ"),
        ("قَلَمُ", "كَلَمُ", "قَلَمُ"),
        ("ذَهَبُ", "دَهَبُ", "ذَهَبُ"),
        ("صَبَاحُ", "سَبَاحُ", "صَبَاحُ"),
        ("طَائِرٌ", "تَائِرٌ", "طَائِرٌ"),
    ]
    correct, distractor, answer = random.choice(pairs)
    return {
        "id": f"ag_{answer}",
        "type": "anti_guess",
        "prompt": "اِنْتَبِهْ جَيِّدًا — أَيُّ كَلِمَةٍ صَحِيحَةٌ؟",
        "display": "لَا تُخَمِّنْ… اُنْظُرْ إِلَى النُّقَطِ وَالْحَرَكَاتِ",
        "options": [correct, distractor],
        "answer": answer,
        "tip": "اُنْظُرْ حَرْفًا حَرْفًا.",
        "item_key": f"antiguess:{answer}",
        "explain_correct": f"الصَّحِيحُ «{answer}». الْفَرْقُ فِي حَرْفٍ وَاحِدٍ فَقَطْ!",
    }


def make_passage_read(passage: dict | None = None) -> dict[str, Any]:
    p = passage or random.choice(TEXTS["passages"])
    return {
        "id": f"pr_{p['id']}",
        "type": "passage_read",
        "prompt": f"اِقْرَأِ النَّصَّ: {p['title']}",
        "display": p["text"],
        "options": ["أَنْهَيْتُ الْقِرَاءَةَ", "أَحْتَاجُ مُسَاعَدَةً"],
        "answer": "أَنْهَيْتُ الْقِرَاءَةَ",
        "tip": f"عَدَدُ الْكَلِمَاتِ تَقْرِيبًا: {p['word_count']}",
        "item_key": f"passage:{p['id']}",
        "explain_correct": "قِرَاءَةٌ رَائِعَةٌ لِلنَّصِّ!",
        "soft": True,
        "passage_id": p["id"],
        "passage": p,
    }


def make_passage_comprehension(passage: dict | None = None) -> dict[str, Any]:
    p = passage or random.choice(TEXTS["passages"])
    q = random.choice(p["comprehension"])
    return {
        "id": f"pc_{p['id']}",
        "type": "passage_comprehension",
        "prompt": q["q"],
        "display": p["text"],
        "options": q["options"],
        "answer": q["answer"],
        "tip": "اِرْجِعْ إِلَى النَّصِّ وَابْحَثْ عَنِ الْجَوَابِ.",
        "item_key": f"pcomp:{p['id']}",
        "explain_correct": f"صَحِيحٌ! «{q['answer']}»",
        "passage_id": p["id"],
    }


def make_repeated_reading(passage: dict | None = None) -> dict[str, Any]:
    p = passage or random.choice(TEXTS["passages"])
    return {
        "id": f"rr_{p['id']}",
        "type": "repeated_reading",
        "prompt": "قِرَاءَةٌ مُتَكَرِّرَةٌ — ثَلَاثُ مَرَّاتٍ",
        "display": p["text"],
        "options": [],
        "answer": None,
        "tip": "الْمَرَّةُ الْأُولَى بِهُدُوءٍ — الثَّانِيَةُ أَوْضَحُ — الثَّالِثَةُ أَسْلَسُ قَلِيلًا",
        "item_key": f"rr:{p['id']}",
        "explain_correct": "تَقَدُّمٌ جَمِيلٌ فِي الطَّلَاقَةِ!",
        "passage": p,
        "rounds": 3,
    }


def make_syllable_blend(word: str | None = None, lesson_key: str | None = None) -> dict[str, Any]:
    """تقطيع ثم إظهار الكلمة. الحكم للوالد: قرأها صح / يحتاج مساعدة."""
    from syllables import LESSONS, spoken_parts, words_up_to

    if word is None:
        cap = 1
        try:
            import database as db

            cap = int(db.get_child().get("syllable_unlocked") or 1)
        except Exception:
            cap = 1
        pool = words_up_to(max(1, min(cap, 8)))
        word = random.choice(pool)
    key = lesson_key
    if key is None:
        key = "mixed"
        for lesson in LESSONS:
            if word in lesson["words"] and lesson["id"] < 9:
                key = lesson["key"]
                break
    return {
        "id": f"blend_{key}_{word}_{random.randint(1000, 9999)}",
        "type": "syllable_blend",
        "prompt": "اِقْرَأِ الْمَقَاطِعَ، ثُمَّ الْكَلِمَةَ",
        "display": word,
        "word": word,
        "options": ["قَرَأَهَا صَحَّ", "يَحْتَاجُ مُسَاعَدَةً"],
        "answer": "قَرَأَهَا صَحَّ",
        "tip": " · ".join(spoken_parts(word)),
        "item_key": f"blend:{key}:{word}",
        "explain_correct": "قِرَاءَةٌ جَمِيلَةٌ",
        "soft": True,
    }


def make_session_blends(count: int = 2) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    used: set[str] = set()
    for _ in range(count * 4):
        if len(found) >= count:
            break
        ex = make_syllable_blend()
        if ex["word"] in used:
            continue
        used.add(ex["word"])
        ex["score_level"] = 0
        found.append(ex)
    return found


def make_mixed_review(weak_items: list[dict] | None = None) -> dict[str, Any]:
    if weak_items:
        item = random.choice(weak_items)
        itype = item.get("item_type", "")
        key = str(item.get("item_key", ""))
        if itype == "syllable_blend" or key.startswith("blend:"):
            parts = key.split(":")
            word = parts[2] if len(parts) >= 3 else None
            lesson_key = parts[1] if len(parts) >= 2 else None
            if word:
                ex = make_syllable_blend(word=word, lesson_key=lesson_key)
                ex["score_level"] = 0
                return ex
        if "haraka" in itype or "haraka" in key:
            return make_haraka_identify()
        if "madd" in itype or "madd" in key:
            return make_madd_compare()
        if "syl" in key:
            return make_syllable_split()
        return make_similar_letter_pick()
    generators = [
        make_similar_letter_pick,
        make_haraka_identify,
        make_madd_compare,
        make_syllable_split,
        make_anti_guess,
    ]
    return random.choice(generators)()


def make_weak_items(weak_items: list[dict] | None = None) -> dict[str, Any]:
    return make_mixed_review(weak_items)


GENERATORS = {
    "similar_letter_pick": make_similar_letter_pick,
    "similar_word_pick": make_similar_word_pick,
    "visual_spot": make_visual_spot,
    "haraka_identify": make_haraka_identify,
    "haraka_compare": make_haraka_compare,
    "read_aloud_prompt": make_read_aloud_prompt,
    "madd_compare": make_madd_compare,
    "madd_pick_long": make_madd_pick_long,
    "madd_pick_short": make_madd_pick_short,
    "sukun_spot": make_sukun_spot,
    "shadda_spot": make_shadda_spot,
    "sukun_shadda_read": make_sukun_shadda_read,
    "syllable_split": make_syllable_split,
    "syllable_blend": make_syllable_blend,
    "word_meaning": make_word_meaning,
    "word_build": make_word_build,
    "sentence_read": make_sentence_read,
    "sentence_comprehension": make_sentence_comprehension,
    "sentence_order": make_sentence_order,
    "anti_guess": make_anti_guess,
    "passage_read": make_passage_read,
    "passage_comprehension": make_passage_comprehension,
    "repeated_reading": make_repeated_reading,
    "mixed_review": make_mixed_review,
    "weak_items": make_weak_items,
}


def generate_exercise(exercise_type: str, **kwargs: Any) -> dict[str, Any]:
    gen = GENERATORS.get(exercise_type, make_similar_letter_pick)
    return gen(**kwargs) if kwargs else gen()


def generate_for_level(level: dict[str, Any], count: int = 15, weak_items: list | None = None) -> list[dict]:
    types = level.get("exercise_types", ["similar_letter_pick"])
    exercises = []
    # أدرج مراجعات للأخطاء إن وُجدت
    review_slots = min(3, len(weak_items or []))
    for i in range(review_slots):
        exercises.append(make_mixed_review(weak_items))
    while len(exercises) < count:
        t = types[len(exercises) % len(types)]
        if t in ("mixed_review", "weak_items"):
            exercises.append(generate_exercise(t, weak_items=weak_items))
        else:
            exercises.append(generate_exercise(t))
    # لا أكثر من 6 أسئلة متتالية دون استراحة مكافأة
    with_breaks = []
    for i, ex in enumerate(exercises):
        with_breaks.append(ex)
        if (i + 1) % 6 == 0 and i + 1 < len(exercises):
            with_breaks.append(
                {
                    "id": f"break_{i}",
                    "type": "mini_reward",
                    "prompt": "اِسْتِرَاحَةُ نَجْمَةٍ!",
                    "display": "خُذْ نَفَسًا… أَنْتَ تَتَقَدَّمُ",
                    "options": ["مُتَابَعَةٌ"],
                    "answer": "مُتَابَعَةٌ",
                    "tip": "أَحْسَنْتَ حَتَّى الْآنَ",
                    "item_key": f"break:{i}",
                    "explain_correct": "هَيَّا نُكْمِلُ بِنَشَاطٍ!",
                    "soft": True,
                }
            )
    return with_breaks


def generate_assessment() -> list[dict[str, Any]]:
    from curriculum import ASSESSMENT_BLUEPRINT

    items = []
    for section in ASSESSMENT_BLUEPRINT:
        for _ in range(section["count"]):
            ex = generate_exercise(section["type"])
            ex["section"] = section["section"]
            ex["section_title"] = section["title"]
            items.append(ex)
    return items


def check_answer(exercise: dict[str, Any], selected: str) -> dict[str, Any]:
    soft = exercise.get("soft", False)
    answer = exercise.get("answer")

    if exercise.get("type") == "mini_reward":
        return {
            "is_correct": True,
            "message": "🌟",
            "explain": exercise.get("explain_correct", ""),
            "show_retry": False,
        }

    if soft:
        if selected == answer:
            return {
                "is_correct": True,
                "message": feedback_message(True),
                "explain": exercise.get("explain_correct", ""),
                "show_retry": False,
            }
        return {
            "is_correct": False,
            "message": feedback_message(False),
            "explain": exercise.get("help_text") or exercise.get("tip", ""),
            "show_retry": True,
            "soft_help": True,
        }

    is_correct = selected == answer
    return {
        "is_correct": is_correct,
        "message": feedback_message(is_correct),
        "explain": (
            exercise.get("explain_correct")
            if is_correct
            else f"{feedback_message(False)}. الصحيح هو «{answer}». {exercise.get('tip', '')}"
        ),
        "correct_answer": answer,
        "show_retry": not is_correct,
    }


def build_printable_cards(limit: int = 12) -> list[dict[str, str]]:
    cards = []
    for pair in LETTERS["similar_pairs"]:
        for w in pair["words"][:2]:
            cards.append(
                {
                    "front": w["word"],
                    "back": f"{w['target']} — {pair['child_tip']}",
                    "category": "حروف متشابهة",
                }
            )
    for w in WORDS["one_syllable"][:6]:
        cards.append(
            {
                "front": w["word"],
                "back": f"{' - '.join(w['syllables'])} | {w['meaning']}",
                "category": "كلمات",
            }
        )
    return cards[:limit]
