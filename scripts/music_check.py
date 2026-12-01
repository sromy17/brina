#!/usr/bin/env python3
"""Music chain check -- run when a mode's line plays but the
music doesn't follow. Tests each link in order and prints a
verdict per link, so the fix targets the actual break:

    source .venv/bin/activate
    python scripts/music_check.py

Links: speaker reachable -> Spotify token on file -> route B
(Spotify Connect) actually audible -> route A (speaker's own
Spotify link) actually audible. Ends by reporting what the
speaker says it's playing.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))

RELAX = "spotify:playlist:25uBcigBmwZS2YaW4Fcfum"


def state(speaker) -> str:
    info = speaker.get_current_transport_info()
    track = speaker.get_current_track_info() or {}
    return (f"state={info.get('current_transport_state')} "
            f"vol={speaker.volume} track={track.get('title')!r} "
            f"uri={(track.get('uri') or '')[:60]}")


def main() -> int:
    import soco

    speakers = list(soco.discover() or [])
    if not speakers:
        print("LINK 1 FAIL: no Sonos discovered on this network.")
        return 1
    speaker = speakers[0]
    print(f"LINK 1 OK: {speaker.player_name} at {speaker.ip_address}")
    print(f"  before: {state(speaker)}")

    from app import spotify_connect
    print(f"LINK 2: token file {'OK' if spotify_connect.available() else 'MISSING'}"
          f" ({spotify_connect.CONFIG})")
    try:
        _cfg = spotify_connect._load()
        _tok = spotify_connect._access_token(_cfg)
        _me = spotify_connect._call("GET", "/me", _tok)
        print(f"  BRINA's Spotify account: {_me.get('display_name')} "
              f"(id: {_me.get('id')}, plan: {(_me.get('product') or '?')})")
        print("  ^^ this must be the SAME account as the Spotify phone app")
    except Exception as e:
        print(f"  account read failed: {e}")

    print("LINK 3: trying route B (Spotify Connect)...")
    ok, msg = spotify_connect.play(RELAX)
    print(f"  connect says: ok={ok} -- {msg}")
    time.sleep(2)
    print(f"  speaker now: {state(speaker)}")
    playing = speaker.get_current_transport_info().get(
        "current_transport_state") == "PLAYING"
    if ok and playing:
        print("VERDICT: route B works. The break is upstream "
              "(server launch env or the mode path) -- tell Remy.")
        return 0

    print("LINK 4: trying route A (speaker's Spotify link, via queue)...")
    try:
        speaker.clear_queue()
        speaker.add_uri_to_queue(RELAX)
        speaker.play_from_queue(0)
        time.sleep(3)
        print(f"  speaker now: {state(speaker)}")
        if speaker.get_current_transport_info().get(
                "current_transport_state") == "PLAYING":
            print("VERDICT: route A (queue form) WORKS.")
            return 0
    except Exception as e:
        print(f"  queue form raised: {e}")
    print("LINK 5: route A variant -- play_uri straight at the speaker...")
    try:
        speaker.play_uri(RELAX)
        time.sleep(3)
        print(f"  speaker now: {state(speaker)}")
        playing = speaker.get_current_transport_info().get(
            "current_transport_state") == "PLAYING"
        print(f"VERDICT: play_uri form {'WORKS' if playing else 'FAILED'}"
              " -- tell Remy this whole output.")
        return 0 if playing else 1
    except Exception as e:
        print(f"  play_uri raised: {e}")
        print("VERDICT: every programmatic route failed -- the break is "
              "the speaker's Spotify link itself. Tell Remy this output.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
