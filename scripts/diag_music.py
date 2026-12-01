#!/usr/bin/env python3
"""Cloud truth vs speaker truth, side by side.

    python scripts/diag_music.py

The failure this hunts (Nov 3, 2026): BRINA's dashboard says
"music on", Spotify's cloud says PLAYING -- and the room hears
nothing. One of the two views is lying. This prints both, then
asks BRINA to start the work playlist and prints both again.

  CLOUD   = Spotify Web API (what BRINA's route B sees/does)
  SPEAKER = SoCo straight to the Sonos (what the room gets)
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))

WORK = os.environ.get(
    "BRINA_WORK_PLAYLIST",
    "spotify:playlist:37hmJYv6wFFQOkIT2krb6k")


def speaker_truth() -> dict:
    import soco
    sp = next((s for s in (soco.discover(timeout=4) or [])
               if s.player_name == "Bedroom"), None)
    if sp is None:
        return {"found": False}
    info = sp.get_current_transport_info()
    track = sp.get_current_track_info()
    return {
        "found": True,
        "state": info.get("current_transport_state"),
        "volume": sp.volume,
        "play_mode": sp.play_mode,
        "title": track.get("title"),
        "artist": track.get("artist"),
        "uri": (track.get("uri") or "")[:80],
    }


def cloud_truth() -> dict:
    from app import spotify_connect as sc
    if not sc.available():
        return {"found": False, "why": "no token file"}
    cfg = sc._load()
    tok = sc._access_token(cfg)
    devs = sc._call("GET", "/me/player/devices", tok).get("devices", [])
    state = sc._call("GET", "/me/player", tok) or {}
    dev = state.get("device") or {}
    item = state.get("item") or {}
    return {
        "found": True,
        "devices": [(d.get("name"), d.get("is_active")) for d in devs],
        "device": dev.get("name"),
        "is_playing": state.get("is_playing"),
        "track": item.get("name"),
        "context": ((state.get("context") or {}).get("uri") or "")[:60],
    }


def show(tag: str) -> None:
    print(f"--- {tag} ---")
    try:
        print("SPEAKER:", speaker_truth())
    except Exception as e:
        print("SPEAKER: error:", e)
    try:
        print("CLOUD:  ", cloud_truth())
    except Exception as e:
        print("CLOUD: error:", e)


def main() -> int:
    show("BEFORE")
    from app import spotify_connect as sc
    print("--- BRINA route B: play the work playlist on Bedroom ---")
    ok, msg = sc.play(WORK, "Bedroom")
    print("route B says:", ok, "|", msg)
    time.sleep(4)
    show("AFTER (4s later)")
    sp, cl = speaker_truth(), cloud_truth()
    print("--- VERDICT ---")
    if sp.get("state") == "PLAYING" and sp.get("title"):
        print("Speaker IS playing:", sp["title"], "-- if the room is")
        print("silent, it is volume/source, not BRINA.")
    elif cl.get("is_playing") and sp.get("state") != "PLAYING":
        print("Cloud says PLAYING but the speaker is", sp.get("state"),
              "-- zombie Connect session. Cure: in the Sonos app,")
        print("play anything on Bedroom once (or unplug/replug the")
        print("speaker), then run this again.")
    elif not cl.get("is_playing"):
        print("Cloud is NOT playing either -- BRINA's call is not")
        print("landing. The route B line above says why.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
