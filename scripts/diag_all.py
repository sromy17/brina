#!/usr/bin/env python3
"""Every music path, speaker-verified, one table.

    python scripts/diag_all.py

Built Nov 3, 2026 after research established: the Spotify Web
API cannot start playback on Sonos (restricted device), and
hand-built x-sonos-spotify URIs were malformed. This runs each
surviving path against the Relax playlist and judges it ONLY by
what the speaker itself reports (state + track title) -- the
cloud's opinion is printed but never trusted.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))

RELAX = "spotify:playlist:25uBcigBmwZS2YaW4Fcfum"
RELAX_URL = "https://open.spotify.com/playlist/25uBcigBmwZS2YaW4Fcfum"


def main() -> int:
    import soco
    from app import sonos_music as sm

    sp = next((s for s in (soco.discover(timeout=4) or [])
               if s.player_name == "Bedroom"), None)
    if sp is None:
        print("Bedroom not found on the LAN")
        return 1
    print(f"speaker: {sp.player_name} at {sp.ip_address}\n")

    print("--- Sonos Favorites on this system ---")
    try:
        favs = sp.music_library.get_sonos_favorites()
        for f in favs or []:
            print("  -", getattr(f, "title", "?"))
        if not favs:
            print("  (none)")
    except Exception as e:
        print("  favorites probe failed:", e)

    results = []
    print("\n--- PATH 1: Sonos Favorite 'BRINA Relax' ---")
    ok, msg = sm.try_favorite(sp, ["BRINA Relax"])
    print(" ", ok, "|", msg)
    results.append(("Favorite", ok))
    _stop(sp)

    print("--- PATH 2: ShareLink (what Home Assistant uses) ---")
    ok, msg = sm.try_sharelink(sp, RELAX)
    print(" ", ok, "|", msg)
    results.append(("ShareLink", ok))
    _stop(sp)

    print("--- PATH 3: ShareLink via open.spotify URL form ---")
    ok, msg = sm.try_sharelink(sp, RELAX_URL)
    print(" ", ok, "|", msg)
    results.append(("ShareLink-URL", ok))
    _stop(sp)

    print("--- PATH 4: Spotify Connect (legacy) ---")
    ok, msg = sm.try_connect(sp, RELAX)
    print(" ", ok, "|", msg)
    results.append(("Connect", ok))
    _stop(sp)

    print("\n=== RESULTS (speaker-verified) ===")
    for name, ok in results:
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    winners = [n for n, ok in results if ok]
    if winners:
        print(f"\nBRINA's chain will use: {winners[0]} first.")
        print("Modes are already wired Favorite -> ShareLink -> Connect.")
    else:
        print("\nNo path played. If the phone Spotify app CAN play to")
        print("Bedroom right now, the Sonos<->Spotify household link is")
        print("fine and this needs the server log + this table together.")
    return 0


def _stop(sp) -> None:
    try:
        if sp.get_current_transport_info().get(
                "current_transport_state") == "PLAYING":
            sp.pause()
    except Exception:
        pass
    time.sleep(1)


if __name__ == "__main__":
    raise SystemExit(main())
