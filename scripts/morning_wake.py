"""Morning wake watcher (Dec 1, 2026) -- the assembly line.

Run as its own terminal tab, like presence_watch:
    python3 scripts/morning_wake.py

At the configured wake time on a configured day (see
morning_config.json -> "wake"; DISABLED until Shravan flips
enabled=true after the in-room test), it runs the assembly:

  1. ECP keypress Home   -- the wake key. Roku's own support
     guidance: a remote key press wakes the player and the
     picture returns; PowerOn is a TV command his 4670RW
     ignores, Home acts on the player itself.
  2. ECP launch "dev"    -- the sideloaded BRINA channel
     opens straight into the Screen / Morning display.
  3. POST /api/system/activate -- her greeting on the Sonos;
     the wake-music tail rides along (morning window).
  4. POST /api/brief/speak    -- the spoken morning brief
     (if "brief": true), after the greeting has room.

The monitor's half of the chain is physics, not code: it
must be asleep from NO SIGNAL (not switched off), sitting on
the Roku's input (or auto-scan on), Deep Sleep off if it has
one -- then the Roku's returning HDMI signal wakes it
(typically 10-15s). Every step logs; a failed step never
aborts the rest of the assembly.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

SERVER = os.environ.get("BRINA_SERVER", "http://127.0.0.1:8000")
POLL = 20  # seconds between clock checks


def load_wake_cfg() -> dict:
    try:
        cfg = json.loads((ROOT / "morning_config.json").read_text())
        return cfg.get("wake") or {}
    except Exception:
        return {}


def should_fire(now: datetime, cfg: dict, last_fired: str) -> bool:
    """Pure gate: enabled, right day, at/past the wake time,
    and not already fired today."""
    if not cfg.get("enabled"):
        return False
    days = cfg.get("days") or []
    if now.strftime("%a") not in days:
        return False
    if now.strftime("%Y-%m-%d") == last_fired:
        return False
    return now.strftime("%H:%M") >= (cfg.get("time") or "07:00")


def _post(path: str) -> None:
    req = urllib.request.Request(SERVER + path, method="POST")
    with urllib.request.urlopen(req, timeout=10) as resp:
        resp.read()


def fire_sequence(cfg: dict, roku, post, sleep) -> list[str]:
    """Back-compat shim: the sequence lives in app/assembly.py
    now (one implementation for the watcher AND the phone's
    Morning Assembly button)."""
    from app.assembly import fire_assembly
    return fire_assembly(cfg, roku, post, sleep)


def main() -> int:
    from app import roku

    print("[morning-wake] watching morning_config.json "
          f"(server {SERVER})", flush=True)
    last_fired = ""
    while True:
        cfg = load_wake_cfg()
        now = datetime.now()
        if should_fire(now, cfg, last_fired):
            print(f"[morning-wake] {now:%Y-%m-%d %H:%M} -- "
                  "morning assembly firing", flush=True)
            fire_sequence(cfg, roku, _post, time.sleep)
            last_fired = now.strftime("%Y-%m-%d")
        time.sleep(POLL)


if __name__ == "__main__":
    raise SystemExit(main())
