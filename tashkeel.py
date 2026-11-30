"""تلوين التشكيل العربي ليراه الطفل بوضوح."""

from __future__ import annotations

import html

HARAKA_COLORS = {
    "\u064B": "#E67E22",
    "\u064C": "#2980B9",
    "\u064D": "#27AE60",
    "\u064E": "#E74C3C",
    "\u064F": "#2980B9",
    "\u0650": "#27AE60",
    "\u0651": "#8E44AD",
    "\u0652": "#7F8C8D",
    "\u0670": "#E67E22",
}

LETTER_COLOR = "#1F3A45"


def is_haraka(ch: str) -> bool:
    return ch in HARAKA_COLORS


def is_arabic_letter(ch: str) -> bool:
    o = ord(ch)
    return (
        0x0621 <= o <= 0x063A
        or 0x0641 <= o <= 0x064A
        or 0x066E <= o <= 0x06D3
        or ch in "ةىآأؤإئء"
    )


def colorize_arabic(text: str, size_em: float | None = None) -> str:
    if not text:
        return ""

    parts: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        if is_haraka(ch):
            color = HARAKA_COLORS[ch]
            esc = html.escape(ch)
            parts.append(
                f'<span class="haraka" style="color:{color};font-weight:900;'
                f'font-size:1.15em;">{esc}</span>'
            )
        elif is_arabic_letter(ch):
            cluster = [ch]
            j = i + 1
            while j < len(text) and is_haraka(text[j]):
                cluster.append(text[j])
                j += 1
            letter_html = (
                f'<span class="ar-letter" style="color:{LETTER_COLOR};'
                f'font-weight:800;">{html.escape(cluster[0])}</span>'
            )
            marks = []
            for m in cluster[1:]:
                color = HARAKA_COLORS.get(m, "#E74C3C")
                marks.append(
                    f'<span class="haraka" style="color:{color};font-weight:900;'
                    f'font-size:1.2em;">{html.escape(m)}</span>'
                )
            parts.append(
                f'<span class="ar-cluster" style="display:inline-block;'
                f'padding:0 0.04em;">{letter_html}{"".join(marks)}</span>'
            )
            i = j
            continue
        else:
            parts.append(html.escape(ch))
        i += 1

    style = f' style="font-size:{size_em}em;"' if size_em else ""
    return f'<span class="tashkeel-text" dir="rtl"{style}>{"".join(parts)}</span>'


def legend_html() -> str:
    items = [
        ("َ", "فتحة", HARAKA_COLORS["\u064E"]),
        ("ُ", "ضمة", HARAKA_COLORS["\u064F"]),
        ("ِ", "كسرة", HARAKA_COLORS["\u0650"]),
        ("ْ", "سكون", HARAKA_COLORS["\u0652"]),
        ("ّ", "شدة", HARAKA_COLORS["\u0651"]),
    ]
    chips = [
        f'<span style="margin:0 0.35rem;font-size:1.05rem;font-weight:800;">'
        f'<span style="color:{c};font-size:1.4em;">{html.escape(m)}</span> {n}</span>'
        for m, n, c in items
    ]
    return (
        '<div class="tashkeel-legend" style="text-align:center;margin:0.4rem 0 0.8rem;'
        'background:#fff;border-radius:14px;padding:0.55rem;border:1px solid #d5e8ef;">'
        + " ".join(chips)
        + "</div>"
    )
