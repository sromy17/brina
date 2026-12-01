#!/usr/bin/env python3
"""Probe the Sonos-NATIVE Spotify paths (Nov 3, 2026).

Route B (Spotify Web API) verdict from diag_music.py: his dev
app's token has never once seen the speaker in the device list,
and play-by-remembered-id gets rejected -- only sessions the
official Spotify app starts make Bedroom visible, and BRINA's
announcements keep killing those. So: stop fighting Connect.

Sonos itself knows how to play Spotify -- it holds the service
account binding. Two native paths to probe:

  PATH 1: a queue URI tagged with the account serial number
          (the missing 'sn=' is the suspected 804 cause).
  PATH 2: Sonos Favorites -- objects the Sonos app itself
          created, carrying the correct binding. If a favorite
          named 'BRINA Relax' exists, try playing it.

    python scripts/diag_favorites.py
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))

RELAX_ID = "25uBcigBmwZS2YaW4Fcfum"


def state(sp) -> str:
    info = sp.get_current_transport_info()
    track = sp.get_current_track_info()
    return (f"state={info.get('current_transport_state')} "
            f"vol={sp.volume} title={track.get('title')!r} "
            f"uri={(track.get('uri') or '')[:70]}")


def main() -> int:
    import soco
    sp = next((s for s in (soco.discover(timeout=4) or [])
               if s.player_name == "Bedroom"), None)
    if sp is None:
        print("Bedroom not found on the LAN")
        return 1
    print("speaker:", sp.player_name, sp.ip_address)

    serial = None
    print("--- Spotify service account (as Sonos sees it) ---")
    try:
        from soco.music_services import MusicService
        ms = MusicService("Spotify")
        accounts = list(ms.accounts or [])
        print("accounts found:", len(accounts))
        for a in accounts:
            serial = getattr(a, "serial_number", None) or serial
            user = getattr(a, "username", "") or ""
            print("  serial:", serial,
                  "| user:", (user[:3] + "***") if user else "?")
    except Exception as e:
        print("  account probe failed:", e)

    print("--- PATH 1: queue URI with account serial ---")
    if serial:
        uri = (f"x-sonos-spotify:spotify%3Aplaylist%3A{RELAX_ID}"
               f"?sid=231&flags=8224&sn={serial}")
        try:
            sp.clear_queue()
            sp.add_uri_to_queue(uri)
            sp.play_from_queue(0)
            time.sleep(4)
            print("  result:", state(sp))
        except Exception as e:
            print("  failed:", e)
        try:
            sp.pause()
        except Exception:
            pass
    else:
        print("  skipped -- no serial number to tag with")

    print("--- PATH 2: Sonos Favorites ---")
    try:
        favs = sp.get_favorites()
    except Exception as e:
        favs = []
        print("  favorites probe failed:", e)
    print("favorites found:", len(favs))
    target = None
    for f in favs:
        title = getattr(f, "title", "?")
        print("  -", title)
        if "brina relax" in title.lower():
            target = f
    if target is not None:
        try:
            sp.clear_queue()
            sp.add_to_queue(target)
            sp.play_from_queue(0)
            time.sleep(4)
            print("  BRINA Relax favorite result:", state(sp))
        except Exception as e:
            print("  favorite play failed:", e)
    else:
        print("  (no 'BRINA Relax' favorite yet -- create the three")
        print("   favorites in the Sonos app, then rerun this)")

    print("--- VERDICT ---")
    print("Whichever PATH line shows PLAYING with a real track")
    print("title is the route BRINA's modes get wired to next.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
