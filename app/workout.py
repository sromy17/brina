"""Workout tracking (Dec 1, 2026) -- the morning list, made
alive. Completions persist in workout_log.json keyed by
date, from three sources that all land in the same place:
a tap on the morning page, a camera-counted set, or the
phone UI. app/morning.py reads today's state back so every
surface (phone page, Roku Morning face via the checkmark
prefix, BRINA's spoken summary) agrees on what's done.

His Fitness Coach law (Nov 4, 2026): counts out loud, set
timers, and an end-of-session summary is MANDATORY -- the
summary endpoint is the one that speaks.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
_LOG = Path(__file__).resolve().parent.parent / "workout_log.json"


def _load() -> dict:
    try:
        return json.loads(_LOG.read_text())
    except Exception:
        return {}


def _save(data: dict) -> None:
    try:
        _LOG.write_text(json.dumps(data, indent=2))
    except Exception:
        pass


def _today() -> str:
    return datetime.now(ET).strftime("%Y-%m-%d")


def completed_today() -> set[str]:
    return set((_load().get(_today()) or {}).get("completed") or [])


def complete(name: str, done: bool = True) -> set[str]:
    data = _load()
    day = data.setdefault(_today(), {"completed": [], "camera": []})
    names = set(day.get("completed") or [])
    if done:
        names.add(name)
    else:
        names.discard(name)
    day["completed"] = sorted(names)
    _save(data)
    return names


def log_camera(exercise: str, reps: int) -> None:
    data = _load()
    day = data.setdefault(_today(), {"completed": [], "camera": []})
    day.setdefault("camera", []).append(
        {"exercise": exercise, "reps": reps,
         "at": datetime.now(ET).strftime("%H:%M")})
    _save(data)
    complete(exercise, True)


def camera_today() -> list[dict]:
    return (_load().get(_today()) or {}).get("camera") or []


def progress(workouts: list[dict]) -> dict:
    done = completed_today()
    return {"done": sum(1 for w in workouts if w.get("name") in done),
            "total": len(workouts)}


def summary_text(workouts: list[dict]) -> str:
    done = completed_today()
    names = [w.get("name", "") for w in workouts]
    finished = [n for n in names if n in done]
    left = [n for n in names if n not in done]
    cam = camera_today()
    reps = sum(c.get("reps", 0) for c in cam)
    if not names:
        return "No morning workout is configured yet."
    if not finished:
        return "The morning workout has not started yet."
    text = (f"Morning workout: {len(finished)} of {len(names)} "
            f"exercises complete")
    if reps:
        text += f", with {reps} camera-counted reps"
    text += "."
    if left:
        text += " Still to go: " + ", ".join(left) + "."
    else:
        text += " That is the full list. Strong start to the day."
    return text
