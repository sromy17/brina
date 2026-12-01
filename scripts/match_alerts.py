#!/usr/bin/env python3
"""Match alerts -- BRINA calls the big games before they start.

    python scripts/match_alerts.py

Polls the shared fixtures engine (app/fixtures.py) every
MATCH_POLL_SECONDS (default 600). When a fixture -- Knicks,
Chelsea, or an elite-vs-elite matchup -- is MATCH_LEAD_MINUTES
(default 30) from kickoff/tipoff, Isabella announces it once on
the Sonos:

    "Big match in about 30 minutes: Bayern Munich at Atletico
     Madrid, Champions League. Kickoff 3:00 PM."
    "Knicks in about 30 minutes: against the Celtics, at home.
     Tipoff 7:30 PM."

Alerted ids persist in .match_alerts_state.json (project root)
so restarts can't double-announce; the file resets daily.
His design constraint (Nov 3, 2026): mornings stay light (the
Morning Brief carries one compact line); the LOUD reminders
belong near game time -- which is what this watcher is for.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))

from app.fixtures import spoken_time, todays_fixtures  # noqa: E402

POLL = int(os.environ.get("MATCH_POLL_SECONDS", "600"))
LEAD = int(os.environ.get("MATCH_LEAD_MINUTES", "30"))
STATE = PROJECT / ".match_alerts_state.json"


def log(msg: str) -> None:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)


def load_alerted() -> set[str]:
    today = datetime.now().strftime("%Y-%m-%d")
    try:
        data = json.loads(STATE.read_text())
        if data.get("date") == today:
            return set(data.get("ids", []))
    except Exception:
        pass
    return set()


def save_alerted(ids: set[str]) -> None:
    STATE.write_text(json.dumps(
        {"date": datetime.now().strftime("%Y-%m-%d"), "ids": sorted(ids)}))


def alert_text(f: dict) -> str:
    matchup = f"{f['away']} at {f['home']}"
    if f["label"]:
        matchup += f". {f['label']}"
    if f["tier"] == "mine":
        head = "Your team plays"
    else:
        head = "Big match"
    return (f"{head} in about {LEAD} minutes: {matchup}, {f['league']}. "
            f"Starts {spoken_time(f['when'])} Eastern.")


def announce(text: str) -> None:
    subprocess.run(
        [sys.executable, str(PROJECT / "scripts" / "announce.py"),
         text, "--sonos", "--volume", "35"],
        cwd=str(PROJECT), timeout=300,
    )


def main() -> int:
    alerted = load_alerted()
    log(f"Match alerts armed. poll={POLL}s lead={LEAD}min already_alerted={len(alerted)}")
    while True:
        try:
            now = datetime.now(tz=None)
            for f in todays_fixtures():
                if f["id"] in alerted or f["state"] != "pre":
                    continue
                delta_min = (f["when"].replace(tzinfo=None) - now).total_seconds() / 60
                if 0 < delta_min <= LEAD:
                    text = alert_text(f)
                    log(f"ALERT -> {text}")
                    announce(text)
                    alerted.add(f["id"])
                    save_alerted(alerted)
        except Exception as e:  # a bad poll must never kill the watcher
            log(f"poll failed ({e}); retrying next cycle")
        time.sleep(POLL)


if __name__ == "__main__":
    raise SystemExit(main())
