"""Regression tests for the Nov 4, 2026 cut-off bug.

The bug: speak_on_sonos treated ANY non-PLAYING transport state
as "the line finished" -- but a Sonos buffering an HTTP file
flickers PLAYING -> TRANSITIONING -> PLAYING mid-line. The
restore fired ~1s in, cutting her off ("All sy--", "sle--") and
replaying the old music.

These tests drive the REAL speak_on_sonos against a fake
speaker with a scripted state timeline (including the flicker)
and assert the restore waits for the line's real duration.

Run: python tests/test_announce_timing.py
"""
from __future__ import annotations

import struct
import sys
import time
import types
import uuid
import wave
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))

OLD_URI = "x-rincon-queue:old-track"


class FakeSpeaker:
    """State timeline for a spoken line: brief STOPPED, brief
    TRANSITIONING, PLAYING, a mid-line TRANSITIONING flicker
    (the bug trigger), PLAYING until the file's duration ends,
    then STOPPED."""

    def __init__(self, line_duration=2.0, flicker=True, never_starts=False):
        self.line_duration = line_duration
        self.flicker = flicker
        self.never_starts = never_starts
        self.volume = 20
        self.play_mode = "NORMAL"
        self.calls = []            # (t, kind, detail)
        self._mode = "old"         # old | line
        self._line_t0 = None
        self._paused = False

    # -- SoCo surface used by the announce pipeline --
    def get_current_transport_info(self):
        return {"current_transport_state": self._state()}

    def get_current_track_info(self):
        if self._mode == "line":
            return {"title": "brina_line", "uri": self._line_url,
                    "position": "0:00:01", "artist": ""}
        return {"title": "Old Song", "uri": OLD_URI,
                "position": "0:01:00", "artist": "Old Artist"}

    def get_queue(self):
        return ["old-queue-item"]

    def clear_queue(self):
        self.calls.append((time.time(), "clear_queue", None))

    def add_to_queue(self, item):
        self.calls.append((time.time(), "add_to_queue", str(item)))

    def play_uri(self, url):
        self.calls.append((time.time(), "play_uri", url))
        if "brina_line" in url:
            self._mode = "line"
            self._line_url = url
            self._line_t0 = time.time()
            self._paused = False
        elif url == OLD_URI:
            self._mode = "old"
            self._paused = False

    def pause(self):
        self._paused = True

    def play(self):
        self._paused = False

    def seek(self, pos):
        pass

    def _state(self):
        if self._paused:
            return "STOPPED"
        if self._mode == "old":
            return "PLAYING"
        if self.never_starts:
            return "STOPPED"
        e = time.time() - self._line_t0
        if e < 0.3:
            return "STOPPED"
        if e < 0.6:
            return "TRANSITIONING"
        if self.flicker and 1.0 <= e < 1.4:
            return "TRANSITIONING"     # <-- the bug trigger
        if e < self.line_duration:
            return "PLAYING"
        return "STOPPED"


def _write_wav(path, seconds):
    rate = 22050
    frames = b"".join(struct.pack("<h", 8000) for _ in range(int(rate * seconds)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(frames)


def run_case(name, fake, line_seconds=2.0):
    import app.announce as ann

    ann.generate_tts = lambda text, out: (_write_wav(out, line_seconds), Path(out))[1]
    soco_stub = types.ModuleType("soco")
    soco_stub.SoCo = lambda ip: fake
    soco_stub.discover = lambda: [fake]
    sys.modules["soco"] = soco_stub

    text = f"Timing probe {uuid.uuid4().hex[:8]}"
    t0 = time.time()
    ok = ann.speak_on_sonos(text, speaker_ip="10.0.0.9")
    wall = time.time() - t0
    plays = [(t, u) for (t, k, u) in fake.calls if k == "play_uri"]
    line_play = next(t for (t, u) in plays if "brina_line" in u)
    restore_play = next((t for (t, u) in plays if u == OLD_URI), None)
    print(f"[{name}] ok={ok} wall={wall:.1f}s "
          f"line_at={line_play - t0:.2f} restore_at="
          f"{(restore_play - t0) if restore_play else None}")
    assert ok, f"{name}: speak returned False"
    assert restore_play is not None, f"{name}: old track never restored"
    held = restore_play - line_play
    assert held >= line_seconds - 0.35, (
        f"{name}: CUT OFF -- restore fired {held:.2f}s into a "
        f"{line_seconds}s line (the flicker bug)")
    assert held <= line_seconds + 3.6, f"{name}: restore too late ({held:.2f}s)"
    print(f"[{name}] PASS -- line held {held:.2f}s of {line_seconds}s")


def main():
    run_case("flicker (the bug)", FakeSpeaker(flicker=True))
    run_case("clean", FakeSpeaker(flicker=False))
    run_case("never starts", FakeSpeaker(never_starts=True), line_seconds=1.5)
    print("ALL ANNOUNCE TIMING TESTS PASS")


if __name__ == "__main__":
    main()
