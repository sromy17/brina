"""Sonos programs -- timed volume shapes. This is how one speaker
that today only plays sleep-rain becomes a whole-day instrument.

A program is just a plan: a list of steps
    {"after_seconds": int, "volume": int, "action": "play"|"pause"|"set_volume"}
Pure functions, fully testable with no speaker. Executing a plan on a
real speaker is a loop that sleeps and applies steps (room.py --sonos
prints the plan; a long-running executor belongs in the server, not a
CLI you have to babysit for 30 minutes).

Programs:
  wake_ramp       -- volume climbs gently over ~10 min at 7:00.
                     Waking to a ramp is categorically nicer than a
                     blaring alarm at full volume.
  sleep_rain_fade -- rain starts at listening volume and fades over
                     ~30 min, then pauses. He falls asleep to rain;
                     the speaker does not play to an empty-awareness
                     room all night, and the fade trains a
                     "getting quieter = falling asleep" cue.
"""
from __future__ import annotations


def _shape(start: int, end: int, minutes: int, steps: int) -> list[dict]:
    if steps < 2:
        raise ValueError("need at least 2 steps")
    total_seconds = minutes * 60
    plan = []
    for i in range(steps):
        frac = i / (steps - 1)
        plan.append({
            "after_seconds": round(frac * total_seconds),
            "volume": round(start + (end - start) * frac),
            "action": "set_volume",
        })
    return plan


def wake_ramp(start_volume: int = 5, end_volume: int = 28,
              minutes: int = 10, steps: int = 6) -> list[dict]:
    plan = _shape(start_volume, end_volume, minutes, steps)
    plan[0] = {**plan[0], "action": "play", "note": "start the morning playlist here"}
    return plan


def sleep_rain_fade(start_volume: int = 20, end_volume: int = 4,
                    minutes: int = 30, steps: int = 7) -> list[dict]:
    plan = _shape(start_volume, end_volume, minutes, steps)
    plan[0] = {**plan[0], "action": "play", "note": "start the rain track/loop here"}
    plan.append({"after_seconds": minutes * 60 + 60, "volume": end_volume,
                 "action": "pause", "note": "rain off -- he's asleep"})
    return plan


PROGRAMS = {
    "wake_ramp": wake_ramp,
    "sleep_rain_fade": sleep_rain_fade,
}


def get_plan(name: str) -> list[dict]:
    if name not in PROGRAMS:
        raise KeyError(name)
    return PROGRAMS[name]()


# --- Sleep rain, executed (Nov 3, 2026) -------------------------
# Until now the fade was a plan nobody ran, and Sleep just played
# whatever sat in the queue -- a playlist could leak into bedtime.
# Rain is now BRINA's own: a synthesized brown-noise loop (no
# service, no stream, works offline), played on repeat, faded
# 15 -> 4 over 30 minutes, then paused. The fade thread bails
# the moment the room takes over (track changed or stopped).

import functools
import http.server
import math
import random
import struct
import threading
import wave
from pathlib import Path

RAIN_PATH = Path("/tmp/brina_rain.wav")
RAIN_PORT = 8767
_rain_server_started = False


def ensure_rain_file() -> Path:
    if RAIN_PATH.exists():
        return RAIN_PATH
    rate = 22050
    seconds = 180
    n = rate * seconds
    out = []
    last = 0.0
    rnd = random.Random(1103)
    for _ in range(n):
        white = rnd.uniform(-1.0, 1.0)
        last = (last + 0.02 * white) / 1.02  # brown-ish integration
        out.append(last * 3.2)
    peak = max(abs(v) for v in out) or 1.0
    scale = 0.8 * 32767 / peak
    # crossfade the loop seam so the repeat is inaudible
    seam = rate * 2
    for i in range(seam):
        f = i / seam
        out[i] = out[i] * f + out[n - seam + i] * (1 - f)
    frames = b"".join(struct.pack("<h", int(v * scale)) for v in out)
    with wave.open(str(RAIN_PATH), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(frames)
    return RAIN_PATH


def _rain_url(speaker_ip: str) -> str:
    global _rain_server_started
    ensure_rain_file()
    import socket

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect((speaker_ip, 1400))
        host = sock.getsockname()[0]
    finally:
        sock.close()
    if not _rain_server_started:
        handler = functools.partial(
            http.server.SimpleHTTPRequestHandler, directory="/tmp")

        class _QuietRain(http.server.HTTPServer):
            def handle_error(self, *args):
                pass

        server = _QuietRain(("0.0.0.0", RAIN_PORT), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        _rain_server_started = True
    return f"http://{host}:{RAIN_PORT}/{RAIN_PATH.name}"


_rain_gen = 0


def cancel_rain() -> None:
    """Supersede any running rain executor (another mode took
    the room, or a newer Sleep tap restarted the fade)."""
    global _rain_gen
    _rain_gen += 1


def execute_sleep_rain(speaker, start_volume: int = 15) -> None:
    """Blocking -- call from a thread. Plays the rain loop and
    runs the fade plan against the live speaker."""
    import time

    cancel_rain()
    gen = _rain_gen
    url = _rain_url(speaker.ip_address)
    speaker.volume = start_volume
    speaker.play_uri(url)
    try:
        speaker.play_mode = "REPEAT_ALL"
    except Exception:
        pass
    plan = sleep_rain_fade(start_volume=start_volume, end_volume=4)
    elapsed = 0
    for step in plan[1:]:
        wait = step["after_seconds"] - elapsed
        if wait > 0:
            time.sleep(wait)
        elapsed = step["after_seconds"]
        if gen != _rain_gen:
            return  # superseded -- a newer mode owns the room
        track = speaker.get_current_track_info() or {}
        if RAIN_PATH.name not in (track.get("uri") or ""):
            try:
                speaker.play_mode = "NORMAL"
            except Exception:
                pass
            return  # the room took over -- stand down
        if step["action"] == "set_volume":
            speaker.volume = step["volume"]
        elif step["action"] == "pause":
            state = speaker.get_current_transport_info().get(
                "current_transport_state")
            if state in ("PLAYING", "TRANSITIONING"):
                speaker.pause()
            try:
                speaker.play_mode = "NORMAL"
            except Exception:
                pass
            return
