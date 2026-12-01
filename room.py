#!/usr/bin/env python3
"""Run a Room Mode from your terminal -- the command-line interface.

    python room.py work
    python room.py movie --sonos     # also control a real Sonos on your LAN
    python room.py sleep --yes       # skip the manual-step prompts

What happens:
  1. It prints (and with --sonos, performs) the automated steps.
  2. For each manual step (a lamp / the desk LED -- no chip, no API) it
     prompts you to flip that one switch and press Enter. You are the
     actuator. The software is honest about that, and the day a smart
     plug shows up, that prompt disappears and the plug does it.
"""
from __future__ import annotations

import argparse
import sys

from app.room_modes import ROOM_MODES, build_plan


def control_sonos(plan: dict) -> list[str]:
    done = []
    sonos_cfg = plan.get("sonos") or {}
    if not sonos_cfg:
        return done
    try:
        import soco
    except ImportError:
        print("  ! soco not installed -- run: pip install -r requirements-real.txt")
        return done
    speakers = list(soco.discover() or [])
    if not speakers:
        print("  ! No Sonos found on this network (server/laptop must be on home Wi-Fi)")
        return done
    for speaker in speakers:
        if sonos_cfg.get("volume") is not None:
            speaker.volume = sonos_cfg["volume"]
            done.append(f"{speaker.player_name}: volume {sonos_cfg['volume']}")
        if sonos_cfg.get("action") == "play":
            speaker.play()
            done.append(f"{speaker.player_name}: play")
        elif sonos_cfg.get("action") == "pause":
            speaker.pause()
            done.append(f"{speaker.player_name}: pause")
    return done


# Friendly names on the command line (the professional mode labels),
# mapped to the internal mode keys.
FRIENDLY_NAMES = {
    "wake up": "wake_up",
    "desk start": "desk_start",
    "daylight": "daylight",
    "video call": "zoom_call",
    "after work": "post_work",
    "evening": "evening_chill",
    "night desk": "night_desk",
    "night bed": "night_bed",
    "sleep": "sleep",
    "weekend": "weekend_late",
    "movie": "movie",
}


def resolve_mode(raw: str) -> str:
    key = raw.strip().lower().replace("-", " ")
    if key in FRIENDLY_NAMES:
        return FRIENDLY_NAMES[key]
    compact = key.replace(" ", "_")
    if compact in ROOM_MODES:
        return compact
    raise SystemExit(
        f"Unknown mode '{raw}'. Try one of: {', '.join(sorted(FRIENDLY_NAMES))}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Activate a Room Mode")
    parser.add_argument("mode", help="a mode name, e.g. 'evening', 'video call', 'sleep'")
    parser.add_argument("--sonos", action="store_true", help="control a real Sonos on this network")
    parser.add_argument("--yes", action="store_true", help="don't prompt on manual steps")
    args = parser.parse_args()

    plan = build_plan(resolve_mode(args.mode))
    print(f"\n== {plan['label']} ==")

    print("\nAutomated (code does this):")
    for step in plan["automated_steps"]:
        print(f"  - {step}")
    if args.sonos:
        for line in control_sonos(plan):
            print(f"  done: {line}")
    else:
        print("  (dry run -- add --sonos at home to actually drive the speaker)")

    if plan["manual_steps"]:
        print("\nYour one job (these devices have no chip yet):")
        for step in plan["manual_steps"]:
            if args.yes:
                print(f"  [ ] {step}")
            else:
                input(f"  Do this, then press Enter: {step} ")
                print("      done.")
    print("\nMode set. Future smart plugs replace the manual list automatically.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
