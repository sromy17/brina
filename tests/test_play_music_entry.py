"""Regression: main._play_music must reach sonos_music with a
real speaker from the registered adapter INSTANCE. The Nov 4 bug
called SonosAdapter._speakers() on the class -> TypeError ->
every dashboard mode's music silently died while the live test
(which hands play_music a speaker directly) kept passing."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app.main as main
from app import sonos_music


class FakeAdapter:
    def __init__(self, sp):
        self._sp = sp

    def _speakers(self):
        return {"Bedroom": self._sp}


def main_test():
    sentinel = object()
    seen = {}

    def fake_play(sp, uri, favorites=()):
        seen["sp"] = sp
        seen["uri"] = uri
        return True, "fake chain ok"

    orig = sonos_music.play_music
    sonos_music.play_music = fake_play
    try:
        main.ADAPTERS["sonos"] = FakeAdapter(sentinel)
        ok, msg = main._play_music("spotify:playlist:xyz", ("BRINA Relax",))
    finally:
        sonos_music.play_music = orig
    assert ok and seen.get("sp") is sentinel and seen.get("uri") == "spotify:playlist:xyz", (ok, seen)
    print("PLAY-MUSIC ENTRY PASS: server entry reaches the chain with a real speaker")


if __name__ == "__main__":
    main_test()
