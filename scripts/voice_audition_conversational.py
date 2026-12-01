#!/usr/bin/env python3
"""Conversational-voice auditions -- BRINA's Aria-target voice check.

    python scripts/voice_audition_conversational.py

Queued Nov 6, 2026: Shravan picked Muse's warm, lighter Aria-style
conversational voice as the feel BRINA should aim for. That exact
voice cannot be exported, so this audition pits the two closest
Kokoro voices -- af_heart (the first Kokoro voice he ever loved)
and af_bella (the warmer American one) -- against the incumbent
bf_isabella, reading CONVERSATIONAL lines instead of mode
announcements: a morning-brief snippet, a chatty sports answer,
and a warm aside. Same lines, same speed for all three, so the
only variable is the voice. He replies with the winning number;
the winner becomes the conversational default and the result
should be noted in BRINA.md (the announcement default in
app/announce.py only changes if he says so explicitly).

Speed: KOKORO_SPEED defaults to 1.0 here (natural conversation,
not the 0.94 announcement calm). Override in the environment to
audition at a different pace.

Note: auditioning replaces what's on the speaker (it restores
the volume afterwards, not the track -- run it when the room's
quiet anyway).
"""
from __future__ import annotations

import functools
import http.server
import os
import sys
import threading
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))
os.environ.setdefault("KOKORO_SPEED", "1.0")

CANDIDATES = [
    ("1", "af_heart", "American, warm -- first Kokoro voice he loved"),
    ("2", "af_bella", "American, warmer / more expressive"),
    ("3", "bf_isabella", "British -- the incumbent default"),
]
LINES = (
    "Good morning, Shravan. It's sixty-eight and sunny in Durham "
    "today, and you've got nothing until your ten o'clock standup, "
    "so it's a nice slow start. "
    "Yeah, I checked for you -- the Knicks tip off at seven thirty "
    "tonight against the Bulls. Want me to put it on the screen "
    "when it starts? "
    "By the way, you left your relax playlist halfway through last "
    "night. I can pick it right back up where you stopped, if you "
    "want."
)
PORT = 8769


def _serve_tmp() -> str:
    import socket

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        host = sock.getsockname()[0]
    finally:
        sock.close()
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler, directory="/tmp")
    server = http.server.HTTPServer(("0.0.0.0", PORT), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return host


def _wait_idle(speaker, timeout: float = 30.0) -> None:
    deadline = time.time() + timeout
    time.sleep(0.6)
    while time.time() < deadline:
        state = speaker.get_current_transport_info().get(
            "current_transport_state")
        if state != "PLAYING":
            return
        time.sleep(0.3)


def main() -> int:
    import soco

    from app.announce import generate_tts

    speakers = list(soco.discover() or [])
    if not speakers:
        print("No Sonos found on the network.")
        return 1
    speaker = speakers[0]
    host = _serve_tmp()
    old_volume = speaker.volume
    files = []
    for num, voice, _desc in CANDIDATES:
        os.environ["KOKORO_VOICE"] = voice
        label = generate_tts(
            f"Option {num}.", Path(f"/tmp/audition_conv_{num}_label.wav"))
        body = generate_tts(LINES, Path(f"/tmp/audition_conv_{num}.wav"))
        files.append((num, voice, label, body))
        print(f"generated option {num}: {voice}")
    try:
        speaker.volume = 30
        for num, voice, label, body in files:
            print(f"playing option {num} ({voice})...")
            speaker.play_uri(f"http://{host}:{PORT}/{label.name}")
            _wait_idle(speaker)
            speaker.play_uri(f"http://{host}:{PORT}/{body.name}")
            _wait_idle(speaker, timeout=90)
            time.sleep(0.8)
    finally:
        speaker.volume = old_volume
    print("Done. Tell Remy the winning number.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
