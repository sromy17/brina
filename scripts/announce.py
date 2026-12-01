#!/usr/bin/env python3
"""Speak an announcement on the Sonos, over whatever is playing.

    python scripts/announce.py "Call in five minutes"
    python scripts/announce.py "Set done. Thirty seconds rest." --sonos

Dry-run by default: prints the six-step pipeline (snapshot -> generate
-> serve -> play -> wait -> restore) so you can learn the flow. With
--sonos on the Mac at home it performs it. Serving uses a short-lived
local HTTP server whose only job is handing that one audio file to the
speaker, then shutting down.
"""
from __future__ import annotations

import argparse
import functools
import http.server
import socket
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.announce import announcement_plan, generate_tts, restore_with_resume, snapshot_speaker

PORT = 8765


def local_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))  # no traffic is sent; this just picks the LAN interface
        return s.getsockname()[0]
    finally:
        s.close()


def serve_once(directory: Path):
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(directory))
    server = http.server.HTTPServer(("0.0.0.0", PORT), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main() -> int:
    parser = argparse.ArgumentParser(description="Announce text on the Sonos")
    parser.add_argument("text", help="what to say")
    parser.add_argument("--sonos", action="store_true", help="actually do it (Mac + home Wi-Fi)")
    parser.add_argument("--volume", type=int, default=40)
    args = parser.parse_args()

    print("\n".join(announcement_plan(args.text, args.volume)))
    if not args.sonos:
        print("\n(dry run -- add --sonos on the Mac at home to perform it)")
        return 0

    import soco
    speakers = list(soco.discover() or [])
    if not speakers:
        print("No Sonos found on this network.")
        return 1
    speaker = speakers[0]

    audio = generate_tts(args.text, Path("/tmp/announce.wav"))
    server = serve_once(audio.parent)
    try:
        snap = snapshot_speaker(speaker)
        speaker.volume = args.volume
        try:
            speaker.play_mode = "NORMAL"
        except Exception:
            pass
        speaker.play_uri(f"http://{local_ip()}:{PORT}/{audio.name}")
        # Wait by WATCHING the speaker, not by guessing a duration.
        # The first live attempt (Session 3, Nov 3) used a fixed sleep
        # (~0.45s/word); the restore fired while the announcement was
        # still starting/finishing and stomped it -- the speaker had
        # fetched the file (two HTTP 200s in the log) but nothing was
        # heard in the room. Poll instead: wait for PLAYING, then wait
        # for it to end, and only then restore.
        deadline = time.time() + 10
        while time.time() < deadline:
            state = speaker.get_current_transport_info().get(
                "current_transport_state"
            )
            if state == "PLAYING":
                break
            time.sleep(0.25)
        deadline = time.time() + 30
        while time.time() < deadline:
            state = speaker.get_current_transport_info().get(
                "current_transport_state"
            )
            if state != "PLAYING":
                break
            time.sleep(0.25)
        restore_with_resume(speaker, snap)
        print(f"Announced on {speaker.player_name} and restored what was playing.")
    finally:
        server.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
