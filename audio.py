"""أصوات تفاعلية قصيرة محلية (بدون إنترنت / بدون تسجيل نطق)."""

from __future__ import annotations

import math
import struct
import wave
from pathlib import Path

import streamlit as st

SOUNDS_DIR = Path(__file__).parent / "assets" / "sounds"


def _write_tone(
    path: Path,
    freqs: list[float],
    duration: float = 0.25,
    volume: float = 0.35,
    sample_rate: int = 22050,
) -> None:
    n = int(sample_rate * duration)
    frames = bytearray()
    for i in range(n):
        t = i / sample_rate
        # envelope لطيف
        env = min(1.0, i / (sample_rate * 0.02)) * min(1.0, (n - i) / (sample_rate * 0.05))
        sample = 0.0
        for f in freqs:
            sample += math.sin(2 * math.pi * f * t)
        sample = sample / max(1, len(freqs))
        value = int(max(-1, min(1, sample * volume * env)) * 32767)
        frames += struct.pack("<h", value)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(frames)


def ensure_sounds() -> dict[str, Path]:
    SOUNDS_DIR.mkdir(parents=True, exist_ok=True)
    catalog = {
        "success": ([523.25, 659.25, 783.99], 0.35),  # C E G
        "encourage": ([392.00, 523.25], 0.3),
        "soft": ([349.23, 440.00], 0.28),
        "star": ([659.25, 880.00, 1046.5], 0.4),
        "click": ([600.0], 0.08),
        "finish": ([523.25, 659.25, 783.99, 1046.5], 0.55),
    }
    paths = {}
    for name, (freqs, dur) in catalog.items():
        path = SOUNDS_DIR / f"{name}.wav"
        if not path.exists():
            _write_tone(path, freqs, duration=dur)
        paths[name] = path
    return paths


def play(name: str = "success") -> None:
    """يشغّل صوتًا تفاعليًا داخل Streamlit إن وُجد الملف."""
    paths = ensure_sounds()
    path = paths.get(name) or paths["success"]
    try:
        with open(path, "rb") as f:
            st.audio(f.read(), format="audio/wav", autoplay=True)
    except Exception:
        pass


def play_html_auto(name: str = "success") -> None:
    """تشغيل تلقائي عبر HTML (يعمل غالبًا بعد تفاعل المستخدم)."""
    paths = ensure_sounds()
    path = paths.get(name) or paths["success"]
    # Streamlit audio widget أوضح وأكثر استقرارًا من base64 autoplay
    try:
        st.audio(str(path), format="audio/wav")
    except Exception:
        pass
