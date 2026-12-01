#!/usr/bin/env python3
"""Calm-voice auditions -- BRINA's next voice, picked by ear.

    python scripts/voice_audition.py

Nov 3, 2026: Isabella won the first crown but longer lines
started sounding "hella robotic" to him, and he asked for a
calmer type. This plays four softer Kokoro voices on the Sonos,
each announcing its own number then reading the Sleep / Relax /
Work lines at speed 0.94 (calmer pacing). He replies with the
number he likes; the winner becomes the default in
app/announce.py and the auditions are over.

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
os.environ.setdefault("KOKORO_SPEED", "0.94")

CANDIDATES = [
    ("1", "bf_alice", "British, soft"),
    ("2", "bf_lily", "British, gentle"),
    ("3", "af_nicole", "American, mellow"),
    ("4", "af_sarah", "American, warm"),
]
LINES = ("Sleep mode engaged. Relax mode engaged. "
         "Ambient profile restored. Work mode engaged.")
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
        label = generate_tts(f"Option {num}.", Path(f"/tmp/audition_{num}_label.wav"))
        body = generate_tts(LINES, Path(f"/tmp/audition_{num}.wav"))
        files.append((num, voice, label, body))
        print(f"generated option {num}: {voice}")
    try:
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
