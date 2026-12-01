"""Room Modes v3 -- FOUR modes. Shravan's restructure (Nov 3, 2026):
the 11-mode v2 was clutter he had to manage; a mode system that
creates work fails its only job. What survived is what he
actually uses:

  Work  -- desk, calls, focus
  Relax -- evening / night chill (absorbs Evening + Night modes)
  Sleep -- rain + fade, everything dark
  Off   -- leaving / shutting the room down

Lamp roles (his correction, Nov 3 -- modes must respect these):
  tall lamp    = BRIGHT / Zoom light. Harsh. Only for calls / work.
  bedside lamp = calm night light. Pairs WITH the desk LED underglow.
  desk LED     = night accent / underglow. Pairs with the bedside lamp.
The lamps are almost never all on together. Modes name lamps
individually, never "all lights".

Flexibility law: `suggested_time` is a SUGGESTION. Modes are
manual-first; the clock may offer, never force.
"""
from __future__ import annotations

ROOM_MODES: dict[str, dict] = {
    "work": {
        "label": "Work",
        "suggested_time": "07:00",
        "days": "weekday",
        "roku": "off",
        "sonos": {"action": "pause", "content": "quiet until he answers the music question"},
        "speak": "Work mode engaged. All desk systems at your disposal. Do you want light music in the background?",
        "ask": "work_music",
        "mac_notify": "Work mode: desk set. Video call? Tall lamp on, it's literally its job.",
        "manual_steps": [
            "Tall lamp: ON if the desk is dark (bright task light)",
            "Bedside lamp + desk LED: OFF (daytime setup)",
            "Blinds: OPEN when the sun is up -- then tall lamp off",
        ],
    },
    "relax": {
        "label": "Relax",
        "suggested_time": "19:30",
        "days": "any",
        "roku": "on",
        "sonos": {"volume": 28, "action": "play", "content": "chill playlist / dinner music"},
        "speak": "Relax mode engaged. Ambient profile restored.",
        "content_env": "BRINA_RELAX_PLAYLIST",
        "mac_notify": "Relax: calm lamp and underglow on, tall lamp off.",
        "manual_steps": [
            "Bedside lamp: ON (calm one)",
            "Desk LED underglow: ON -- it pairs with the bedside lamp",
            "Tall lamp: OFF (too harsh for this)",
        ],
    },
    "sleep": {
        "label": "Sleep",
        "suggested_time": "00:00",
        "days": "any",
        "sonos": {"volume": 15, "action": "play", "content": "RAIN -- his sleep sound at 15, with a fade-out (see SONOS.md)"},
        "sonos_program": "sleep_rain_fade",
        "speak": "Sleep mode engaged.",
        "mac_notify": "Sleep: rain on with fade, every lamp off.",
        "manual_steps": [
            "Bedside lamp: OFF",
            "Desk LED underglow: OFF",
            "Tall lamp: OFF",
        ],
    },
    "workout": {
        "label": "Workout",
        "days": "any",
        "sonos": {"volume": 35, "action": "play", "content": "his rap playlist"},
        "speak": "Workout mode engaged.",
        "content_env": "BRINA_WORKOUT_PLAYLIST",
        "mac_notify": "Workout: rap playlist on. Tall lamp if you want it bright.",
        "manual_steps": [
            "Tall lamp: ON if you want it bright (optional)",
        ],
    },
    "off": {
        "label": "Off",
        "manual_only": True,
        "roku": "off",
        "sonos": {"volume": 0, "action": "pause", "content": "everything stops"},
        "speak": "All systems standing down. The house is yours.",
        "mac_notify": "Off: room shut down. See you when you're back.",
        "manual_steps": [
            "Tall lamp: OFF",
            "Bedside lamp: OFF",
            "Desk LED underglow: OFF",
        ],
    },
}


def resolve(name: str) -> dict:
    return ROOM_MODES[name]


def build_plan(name: str) -> dict:
    mode = resolve(name)
    automated = []
    sonos = mode.get("sonos") or {}
    if sonos:
        vol = f", volume {sonos['volume']}" if sonos.get("volume") is not None else ""
        automated.append(f"Sonos: {sonos.get('action')}{vol} -- {sonos.get('content')}")
    if mode.get("sonos_program"):
        automated.append(f"Sonos program: {mode['sonos_program']} (see app/sonos_programs.py)")
    if mode.get("roku") == "off":
        automated.append("Roku: power OFF -- its signal dies and the monitor falls back to the laptop (HDMI 1)")
    elif mode.get("roku") == "on":
        automated.append("Roku: power ON -- aquarium duty on the big screen")
    if mode.get("mac_notify"):
        automated.append(f"Mac notification: \"{mode['mac_notify']}\"")
    if mode.get("suggested_time"):
        automated.append(
            f"Suggested at {mode['suggested_time']} ({mode.get('days', 'any')}) -- "
            "a prompt you can ignore, never an automatic flip")
    return {
        "name": name,
        "label": mode["label"],
        "automated_steps": automated,
        "manual_steps": list(mode.get("manual_steps", [])),
        "sonos": sonos,
        "roku": mode.get("roku"),
        "speak": mode.get("speak"),
        "ask": mode.get("ask"),
        "content_env": mode.get("content_env"),
        "sonos_program": mode.get("sonos_program"),
        "mac_notify": mode.get("mac_notify"),
        "suggested_time": mode.get("suggested_time"),
        "manual_only": bool(mode.get("manual_only")),
    }
