"""The morning assembly sequence (Dec 1, 2026) -- ONE
implementation, two callers: scripts/morning_wake.py (the
scheduled watcher) and POST /api/morning/start (the phone's
Morning Assembly button). Steps, each logged, none fatal:

  1. ECP keypress Home   -- the wake key (Roku's own guidance:
     a key press wakes the player, the picture returns;
     PowerOn is a TV command his 4670RW ignores).
  2. ECP launch channel  -- the BRINA channel opens; in the
     morning its first payload promotes the Morning face.
  3. POST /api/system/activate -- her greeting on the Sonos
     (the wake-music tail rides along in the morning window).
  4. POST /api/brief/speak     -- the spoken brief, if the
     wake config asks for it, after the greeting has room.
"""
from __future__ import annotations


def fire_assembly(cfg: dict, roku, post, sleep, wake_screen: bool = True) -> list[str]:
    log = []

    def step(name, fn):
        try:
            fn()
            log.append(f"OK   {name}")
        except Exception as e:
            log.append(f"FAIL {name}: {e}")
        print(f"[assembly] {log[-1]}", flush=True)

    if wake_screen:
        step("ECP keypress Home (wake)", lambda: roku.keypress("Home"))
        sleep(2.5)
        step("ECP launch BRINA channel",
             lambda: roku.launch(cfg.get("channel") or "dev"))
    if cfg.get("music", True):
        step("Morning music underlay (Relax, soft)",
             lambda: post("/api/morning/underlay"))
    step("Sonos greeting (system activate)",
         lambda: post("/api/system/activate"))
    if cfg.get("brief", True):
        sleep(8)
        step("Spoken morning brief", lambda: post("/api/brief/speak"))
        if cfg.get("music", True):
            step("Music up (brief done)",
                 lambda: post("/api/morning/underlay/raise"))
    return log
