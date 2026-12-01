#!/usr/bin/env python3
"""Live room test -- runs the real BRINA flows against the real
speaker and prints a timestamped timeline, so a failure shows
exactly where it happened instead of becoming a vibe.

    python scripts/live_room_test.py

Steps:
  1. Start the Relax playlist (ShareLink chain).
  2. Speak the Relax line over the music -- the line must play
     for its FULL duration before the music resumes (this is
     the Nov 4 cut-off regression test, live).
  3. Switch to the Workout playlist via the chain.
  4. Sleep: line + rain; rain must be the current track.
Ends with the speaker paused. Nothing here touches the server.
"""
from __future__ import annotations

import sys
import threading
import time
import wave
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))

RELAX = "spotify:playlist:25uBcigBmwZS2YaW4Fcfum"
WORKOUT = "spotify:playlist:2mvviqSZae8IGv1Wd8Ieca"
T0 = time.time()
STOP = threading.Event()


def log(msg: str) -> None:
    print(f"[{time.time() - T0:6.2f}s] {msg}", flush=True)


def watch(sp) -> None:
    last = None
    while not STOP.is_set():
        try:
            st = sp.get_current_transport_info().get("current_transport_state")
            tr = sp.get_current_track_info()
            cur = (st, (tr.get("title") or "")[:28],
                   (tr.get("uri") or "").split("/")[-1][:26], sp.volume)
        except Exception as e:
            cur = ("ERR", str(e)[:40], "", "")
        if cur != last:
            log(f"STATE {cur[0]:<13} track={cur[1]!r} uri~{cur[2]} vol={cur[3]}")
            last = cur
        time.sleep(0.2)


def line_duration(text: str) -> float:
    from app.announce import generate_tts
    import hashlib
    import os
    voice = os.environ.get("KOKORO_VOICE", "bf_isabella")
    speed = os.environ.get("KOKORO_SPEED", "0.94")
    cache = Path("/tmp") / ("brina_line_" + hashlib.sha1(
        f"{voice}:{speed}:{text}".encode()).hexdigest()[:12] + ".wav")
    if not cache.exists():
        generate_tts(text, cache)
    with wave.open(str(cache)) as w:
        return w.getnframes() / float(w.getframerate())


def main() -> int:
    import soco
    from app import sonos_music as sm
    from app.announce import speak_on_sonos

    sp = next((s for s in (soco.discover(timeout=4) or [])
               if s.player_name == "Bedroom"), None)
    if sp is None:
        print("Bedroom not found")
        return 1
    try:
        sp.play_mode = "NORMAL"  # clear any leftover rain repeat
    except Exception:
        pass
    threading.Thread(target=watch, args=(sp,), daemon=True).start()
    results = []

    log("STEP 1: Relax playlist via the chain")
    ok, msg = sm.play_music(sp, RELAX, ("BRINA Relax",))
    log(f"  -> {ok} {msg}")
    results.append(("relax music plays", ok))
    sp.volume = 28
    log("  ...listen: 5s of the Relax playlist")
    time.sleep(5)

    line = "Relax mode engaged. Ambient profile restored."
    dur = line_duration(line)
    log(f"STEP 2: speak the Relax line over the music (line is {dur:.1f}s)")
    t_start = time.time()
    ok = speak_on_sonos(line, volume=30, speaker_ip=sp.ip_address)
    held = time.time() - t_start
    log(f"  -> speak ok={ok}; interruption lasted {held:.1f}s")
    good = ok and held >= dur + 1.2  # line + restore round-trip
    results.append((f"line not cut off (held {held:.1f}s >= {dur + 1.2:.1f}s)", good))
    time.sleep(2)
    tr = sp.get_current_track_info()
    resumed = "brina_line" not in (tr.get("uri") or "")
    log(f"  -> after restore, track={tr.get('title')!r}")
    results.append(("music resumed after the line", resumed))

    log("STEP 3: Workout playlist via the chain")
    ok, msg = sm.play_music(sp, WORKOUT, ("BRINA Workout",))
    log(f"  -> {ok} {msg}")
    # A state-only verify can pass on a buffer blip a human
    # never hears -- require a real title and dwell so the
    # room can actually confirm it (his catch, Nov 4, 2026).
    heard_title = ""
    for _ in range(20):
        heard_title = sp.get_current_track_info().get("title") or ""
        if heard_title:
            break
        time.sleep(0.4)
    log(f"  -> audible track: {heard_title!r} -- listen: 8s of Workout")
    results.append((f"workout music plays ({heard_title})",
                    ok and bool(heard_title)))
    time.sleep(8)

    log("STEP 4: Sleep -- line, then rain")
    speak_on_sonos("Sleep mode engaged.", volume=30,
                   speaker_ip=sp.ip_address)
    from app.sonos_programs import cancel_rain, execute_sleep_rain
    t = threading.Thread(target=execute_sleep_rain,
                         args=(sp,), kwargs={"start_volume": 15},
                         daemon=True)
    t.start()
    time.sleep(4)
    tr = sp.get_current_track_info()
    rain = "brina_rain" in (tr.get("uri") or "")
    log(f"  -> track={tr.get('title')!r} uri~{(tr.get('uri') or '')[-30:]}")
    results.append(("rain is playing", rain))
    cancel_rain()
    try:
        sp.pause()
        sp.play_mode = "NORMAL"  # never leave REPEAT_ALL behind
    except Exception:
        pass

    STOP.set()
    print("\n=== LIVE RESULTS ===")
    for name, ok in results:
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    return 0 if all(ok for _, ok in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
