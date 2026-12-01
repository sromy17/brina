#!/usr/bin/env python3
"""Arrival Detection v1 -- BRINA notices Shravan coming home.

    PHONE_IP=10.5.1.x python scripts/presence_watch.py
    PHONE_IP=10.5.1.x PHONE_MAC=aa:bb:.. python scripts/presence_watch.py

How it works (no cloud, no tracking service): this Mac sits on the
home LAN. His iPhone, when home, is on the same LAN. Every
PRESENCE_POLL_SECONDS the watcher checks whether the phone answers
a ping or shows up in the ARP table. State machine:

  baseline  first sighting just syncs state (he's already home --
            no greeting for a homecoming that didn't happen)
  HOME   -> AWAY after PRESENCE_AWAY_AFTER seconds unseen:
            if the Sonos is playing, pause it (leaving wind-down)
  AWAY   -> HOME on sighting: Isabella greets him on the Sonos
            through the proven announce pipeline, with a cooldown
            so network flaps can't spam greetings. Then, if the
            speaker is idle, relax music starts (queue, vol 28) --
            and departure only ever pauses what BRINA started.

Honest envelope: the watcher runs on the Mac, so it guards the
room when the Mac is home and awake (WFH days, evenings, weekends).
The phone's identifiers come from environment variables only --
nothing about them is stored in this repo.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent

PHONE_IP = os.environ.get("PHONE_IP", "").strip()
PHONE_MAC = os.environ.get("PHONE_MAC", "").strip().lower()
POLL = int(os.environ.get("PRESENCE_POLL_SECONDS", "30"))
AWAY_AFTER = int(os.environ.get("PRESENCE_AWAY_AFTER", "180"))
GREET_COOLDOWN = 20 * 60


def log(msg: str) -> None:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)


def norm_mac(mac: str) -> str:
    return ":".join(part.lstrip("0") or "0" for part in mac.lower().split(":"))


def phone_seen() -> bool:
    if PHONE_IP:
        r = subprocess.run(
            ["ping", "-c", "1", "-W", "1000", PHONE_IP],
            capture_output=True, text=True, timeout=5,
        )
        if r.returncode == 0:
            return True
    if PHONE_MAC:
        r = subprocess.run(["arp", "-a"], capture_output=True, text=True, timeout=5)
        target = norm_mac(PHONE_MAC)
        for line in r.stdout.splitlines():
            m = re.search(r"\(([0-9.]+)\) at ([0-9a-f:]+)", line)
            if m and norm_mac(m.group(2)) == target:
                return True
    return False


def greet() -> None:
    hour = datetime.now().hour
    if hour >= 17:
        text = "Welcome home, Shravan. Relax is ready when you are."
    elif hour >= 12:
        text = "Welcome home, Shravan."
    else:
        text = "Morning, Shravan. Welcome home."
    log(f"ARRIVAL -> greeting: {text!r}")
    subprocess.run(
        [sys.executable, str(PROJECT / "scripts" / "announce.py"),
         text, "--sonos", "--volume", "35"],
        cwd=str(PROJECT), timeout=180,
    )


# Arrival music (his ask, Nov 3, 2026): on arrival, if the speaker
# is idle, start the queue at Relax volume. The rules that keep it
# assistance instead of a fight:
#   - if HE already has music on, we never touch it;
#   - on departure we only pause what WE started, and only if the
#     track on the speaker is still the one we started.
_auto = {"started": False, "uri": None}


def _speaker():
    import soco
    speakers = list(soco.discover() or [])
    return speakers[0] if speakers else None


def arrival_music() -> None:
    try:
        s = _speaker()
        if s is None:
            return
        state = s.get_current_transport_info().get("current_transport_state")
        if state == "PLAYING":
            log("ARRIVAL -> music already playing (his choice); leaving it alone.")
            return
        s.volume = 28
        s.play()
        time.sleep(1)
        _auto["started"] = True
        _auto["uri"] = (s.get_current_track_info() or {}).get("uri")
        log("ARRIVAL -> started relax music (queue, volume 28).")
    except Exception as e:
        log(f"ARRIVAL -> music start skipped ({e})")


def departure_wind_down() -> None:
    try:
        s = _speaker()
        if s is None:
            return
        state = s.get_current_transport_info().get("current_transport_state")
        if state != "PLAYING":
            log("DEPARTURE -> Sonos already quiet; nothing to wind down.")
            return
        current_uri = (s.get_current_track_info() or {}).get("uri")
        if _auto["started"] and current_uri == _auto["uri"]:
            s.pause()
            _auto["started"] = False
            log("DEPARTURE -> paused the music BRINA started.")
        elif _auto["started"]:
            log("DEPARTURE -> he changed the music since arrival; leaving it on.")
            _auto["started"] = False
        else:
            log("DEPARTURE -> music is his, not BRINA's; leaving it on.")
    except Exception as e:  # never let a Sonos hiccup kill the watcher
        log(f"DEPARTURE -> wind-down skipped ({e})")


def main() -> int:
    if not PHONE_IP and not PHONE_MAC:
        print("Set PHONE_IP (iPhone: Settings > Wi-Fi > (i) > IP Address)"
              " and/or PHONE_MAC first.")
        return 2
    log(f"Presence watch armed. poll={POLL}s away_after={AWAY_AFTER}s "
        f"ip={'set' if PHONE_IP else '-'} mac={'set' if PHONE_MAC else '-'}")
    state: str | None = None  # None = unsynced baseline
    last_seen = 0.0
    last_greet = 0.0
    while True:
        try:
            seen = phone_seen()
        except Exception as e:
            log(f"check failed ({e}); treating as unseen")
            seen = False
        now = time.time()
        if seen:
            last_seen = now
            if state is None:
                state = "HOME"
                log("Baseline: phone is home. Watching for departures/arrivals.")
            elif state == "AWAY":
                state = "HOME"
                if now - last_greet >= GREET_COOLDOWN:
                    last_greet = now
                    greet()
                    arrival_music()
                else:
                    log("ARRIVAL -> inside greeting cooldown; stayed quiet.")
        else:
            if state == "HOME" and now - last_seen > AWAY_AFTER:
                state = "AWAY"
                log(f"Phone unseen for {AWAY_AFTER}s -> AWAY.")
                departure_wind_down()
            elif state is None and now - last_seen > AWAY_AFTER and last_seen == 0.0:
                # Started while he was out: first full window decides.
                state = "AWAY"
                log("Baseline: phone not seen in the first window -> AWAY.")
        time.sleep(POLL)


if __name__ == "__main__":
    raise SystemExit(main())
