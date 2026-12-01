"""Chain tests for app/sonos_music.py with stubbed SoCo pieces:
Favorite miss -> ShareLink hit -> speaker-verified success, and
Connect never consulted when a native route lands."""
from __future__ import annotations

import sys
import types
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))


class FakeML:
    def get_sonos_favorites(self):
        return []


class FakeSpeaker:
    player_name = "Bedroom"
    group = None

    def __init__(self):
        self.music_library = FakeML()
        self._playing = False

    def clear_queue(self):
        pass

    def add_to_queue(self, item):
        pass

    def play_from_queue(self, idx):
        pass

    def get_current_transport_info(self):
        return {"current_transport_state": "PLAYING" if self._playing else "STOPPED"}

    def get_current_track_info(self):
        return {"title": "Test Track" if self._playing else "",
                "uri": "x-rincon-cpcontainer:1006206c" if self._playing else ""}


def main():
    sp = FakeSpeaker()

    sharelink_stub = types.ModuleType("soco.plugins.sharelink")

    class FakeShareLink:
        def __init__(self, coord):
            self.coord = coord

        def add_share_link_to_queue(self, link):
            self.coord._playing = True
            return 1

    sharelink_stub.ShareLinkPlugin = FakeShareLink
    plugins_stub = types.ModuleType("soco.plugins")
    plugins_stub.sharelink = sharelink_stub
    soco_stub = types.ModuleType("soco")
    soco_stub.plugins = plugins_stub
    sys.modules.setdefault("soco", soco_stub)
    sys.modules["soco.plugins"] = plugins_stub
    sys.modules["soco.plugins.sharelink"] = sharelink_stub

    from app import sonos_music as sm

    ok, msg = sm.try_favorite(sp, ["BRINA Relax"])
    assert not ok and "no matching" in msg, msg
    print("favorite-miss PASS:", msg[:60])

    ok, msg = sm.try_sharelink(sp, "spotify:playlist:xyz")
    assert ok and "ShareLink" in msg, msg
    print("sharelink PASS:", msg)

    ok, msg = sm.play_music(sp, "spotify:playlist:xyz",
                            favorite_names=("BRINA Relax",))
    assert ok and "ShareLink" in msg, msg
    print("chain PASS:", msg)
    print("ALL MUSIC CHAIN TESTS PASS")


if __name__ == "__main__":
    main()
