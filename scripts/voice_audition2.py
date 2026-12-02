#!/usr/bin/env python3
"""Voice auditions, round 2 -- the naturalness hunt.

    python scripts/voice_audition2.py

Dec 2, 2026: Isabella at 0.90 still sounds synthetic to
him; he wants a voice closer to a modern call voice. All
four candidates already live inside the Kokoro voice pack
on his Mac -- zero downloads. Each announces its number,
then reads the same morning line at speed 0.90. He replies
with the winning number and it becomes KOKORO_VOICE's
default everywhere.

Run it when the room's quiet: it takes the speaker over
(restores the volume afterwards, not the track).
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
os.environ["KOKORO_SPEED"] = "0.90"

CANDIDATES = [
    ("1", "af_heart", "American -- Kokoro's most natural, community favorite"),
    ("2", "bf_emma", "British -- warm and expressive"),
    ("3", "af_bella", "American -- bright and expressive"),
    ("4", "bf_isabella", "British -- the current voice, for comparison"),
]
LINE = ("Good morning, Shravan. It's fifty three degrees and clear "
        "in Durham. Chelsea play at two thirty, and your first "
        "meeting is at eight.")
PORT = 8768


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


def _wait_idle(speaker, timeout: float = 45.0) -> None:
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
        label = generate_tts(f"Option {num}.", Path(f"/tmp/aud2_{num}_label.wav"))
        body = generate_tts(LINE, Path(f"/tmp/aud2_{num}.wav"))
        files.append((num, voice, label, body))
        print(f"generated option {num}: {voice}")
    try:
        try:
            speaker.play_mode = "NORMAL"
        except Exception:
            pass
        speaker.volume = 30
        for num, voice, label, body in files:
            print(f"playing option {num} ({voice})...")
            speaker.play_uri(f"http://{host}:{PORT}/{label.name}")
            _wait_idle(speaker)
            speaker.play_uri(f"http://{host}:{PORT}/{body.name}")
            _wait_idle(speaker, timeout=60)
            time.sleep(0.8)
    finally:
        speaker.volume = old_volume
    print("Done. Tell Remy the winning number.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
