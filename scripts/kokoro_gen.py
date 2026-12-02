#!/usr/bin/env python3
"""Standalone Kokoro speech generator — run by whichever Python has
kokoro-onnx installed (on Shravan's Mac today that is the Homebrew
Python 3.10; the BRINA venv is 3.9 and cannot host onnxruntime's
current wheels — see BRINA.md tech-debt note).

    python3.10 scripts/kokoro_gen.py "Text to speak" /tmp/out.wav af_heart

Writes a WAV (24 kHz, 16-bit) and prints the sample rate. No project
imports: this file is the bridge between the two environments, and
it disappears the day the environments are consolidated.
"""
from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL = PROJECT_ROOT / "models" / "kokoro-v1.0.onnx"
VOICES = PROJECT_ROOT / "models" / "voices-v1.0.bin"


def main() -> int:
    text, out_path = sys.argv[1], Path(sys.argv[2])
    voice = sys.argv[3] if len(sys.argv) > 3 else "bf_isabella"
    from kokoro_onnx import Kokoro
    import soundfile as sf

    kokoro = Kokoro(str(MODEL), str(VOICES))
    lang = "en-gb" if voice.startswith("b") else "en-us"
    import os as _os
    speed = float(_os.environ.get("KOKORO_SPEED", "0.85"))
    # Paragraph breaks (the brief joins its sections with a
    # blank line) become a real beat of silence between
    # sections -- his note Dec 2, 2026: slower, with pauses.
    parts = [p.strip() for p in text.split("\n\n") if p.strip()]
    if len(parts) <= 1:
        samples, rate = kokoro.create(text, voice=voice, speed=speed, lang=lang)
    else:
        import numpy as np

        chunks = []
        rate = 24000
        for p in parts:
            s, rate = kokoro.create(p, voice=voice, speed=speed, lang=lang)
            chunks.append(s)
            chunks.append(np.zeros(int(rate * 0.65), dtype="float32"))
        samples = np.concatenate(chunks[:-1])
    sf.write(str(out_path), samples, rate)
    print(f"kokoro: voice={voice} rate={rate} -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
