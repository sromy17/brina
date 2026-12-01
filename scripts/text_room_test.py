"""TEXT ROOM TEST -- silent, no-Sonos simulation of the whole show.

Boots the real BRINA server against a simulated speaker
(scripted to behave like the real Sonos: Connect sessions,
line flicker, the 804 route) and runs Power -> Relax ->
Workout -> Work+Yes -> Sleep -> Off, narrating everything as
text. Nothing plays out loud; no speaker is touched. Paste
the whole output back to Remy for troubleshooting.

    python scripts/text_room_test.py

(Developer notes: FULL SERVER end-to-end test -- the one that should have
existed all along (Nov 4, 2026).

Boots the REAL FastAPI server (ADAPTER_MODE=real) against a
fake Sonos that reproduces Shravan's room, then drives the
actual HTTP endpoints the dashboard uses:

  his Spotify CONNECT session playing (empty Sonos queue --
  the state his speaker is in when he powers on over music
  he started from his phone)
  -> POST /api/system/activate        (Power)
  -> POST /api/room-modes/relax       (line, then playlist)
  -> POST /api/room-modes/work + answer yes
  -> POST /api/room-modes/sleep       (line, then rain)
  -> POST /api/room-modes/off

The fake models observed speaker behaviour: lines flicker
TRANSITIONING mid-play; a bare x-sonos-spotify track URI is
rejected (UPnP 804) when the queue is empty (Connect session)
but accepted as a queue track when the queue holds content.

Run: /tmp/brina-test-venv/bin/python tests/test_server_e2e.py
"""
from __future__ import annotations

import json
import os
import struct
import sys
import threading
import time
import types
import urllib.request
import wave
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))

os.environ.setdefault("ADAPTER_MODE", "real")
os.environ["BRINA_RELAX_PLAYLIST"] = "https://open.spotify.com/playlist/25uBcigBmwZS2YaW4Fcfum"
os.environ["BRINA_WORKOUT_PLAYLIST"] = "https://open.spotify.com/playlist/2mvviqSZae8IGv1Wd8Ieca"
os.environ["BRINA_WORK_PLAYLIST"] = "https://open.spotify.com/playlist/0ojIpfTvW8xp27gd8oiqVp"

T0 = time.time()
EVENTS: list[str] = []


def ev(msg: str) -> None:
    EVENTS.append(f"[{time.time() - T0:6.2f}s] {msg}")


TITLES = {"25uBcig": "But Me", "2mvviqS": "One Step Closer",
          "0ojIpf": "Deep Focus", "TRACKHIS": "His Song"}


class FakeML:
    def get_sonos_favorites(self):
        return []


class FakeSpeaker:
    uid = "RINCON_FAKE"
    player_name = "Bedroom"
    ip_address = "10.9.9.9"

    def __init__(self):
        self.volume = 22
        self.play_mode = "NORMAL"
        self.music_library = FakeML()
        self.group = types.SimpleNamespace(coordinator=self)
        self.queue: list = []
        self.content = "connect"       # connect | queue | line | rain | none
        self.track = {"title": "His Song", "artist": "His Artist",
                      "album": "His Album", "album_art_uri": None,
                      "uri": "x-sonos-spotify:spotify%3atrack%3aTRACKHIS",
                      "position": "0:01:12", "duration": "0:03:30"}
        self._line_t0 = None
        self._line_dur = 0.0
        self._line_url = ""
        self._paused = False

    # -- state --
    def _state(self):
        if self._paused:
            return "PAUSED_PLAYBACK"
        if self.content == "line":
            e = time.time() - self._line_t0
            if e < 0.2:
                return "STOPPED"
            if e < 0.45:
                return "TRANSITIONING"
            if 0.9 <= e < 1.2:
                return "TRANSITIONING"      # the flicker
            if e < self._line_dur:
                return "PLAYING"
            return "STOPPED"
        if self.content in ("connect", "queue", "rain"):
            return "PLAYING"
        return "STOPPED"

    def get_current_transport_info(self):
        return {"current_transport_state": self._state()}

    def get_current_track_info(self):
        if self.content == "line":
            st = self._state()
            if st == "STOPPED" and time.time() - self._line_t0 >= self._line_dur:
                return {"title": "", "uri": self._line_url, "position": "0:00:00",
                        "artist": "", "album": "", "album_art_uri": None}
            return {"title": "", "uri": self._line_url, "position": "0:00:01",
                    "artist": "", "album": "", "album_art_uri": None}
        if self.content == "rain":
            return {"title": "", "uri": "http://10.9.9.1:8767/brina_rain.wav",
                    "position": "0:00:30", "artist": "", "album": "",
                    "album_art_uri": None}
        return dict(self.track)

    def get_queue(self):
        return list(self.queue)

    # -- commands (all logged) --
    def clear_queue(self):
        ev("CLEAR QUEUE")
        self.queue = []

    def add_to_queue(self, item):
        ev(f"ADD TO QUEUE {str(item)[:40]}")
        self.queue.append(item)
        return len(self.queue) - 1

    def add_uri_to_queue(self, uri):
        return self.add_to_queue({"uri": uri})

    def play_uri(self, url):
        ev(f"PLAY_URI {url[:70]}")
        base = url.rsplit("/", 1)[-1]
        if base.startswith(("brina_line", "brina_live", "brina_say")):
            p = Path("/tmp") / base
            with wave.open(str(p)) as w:
                self._line_dur = w.getnframes() / float(w.getframerate())
            self.content = "line"
            self._line_url = url
            self._line_t0 = time.time()
            self._paused = False
            return
        if "brina_rain" in url:
            self.content = "rain"
            self._paused = False
            return
        if url.startswith("x-sonos-spotify"):
            if not self.queue:
                ev("  !! play_uri REJECTED (UPnP 804 -- Connect session, empty queue)")
                raise Exception("UPnP Error 804")
            self.content = "queue"
            self._paused = False
            return
        self.content = "queue"
        self._paused = False

    def play_from_queue(self, idx):
        item = self.queue[idx]
        link = item.get("link", "") if isinstance(item, dict) else ""
        title = next((t for k, t in TITLES.items() if k in link), "Queued Track")
        ev(f"PLAY_FROM_QUEUE[{idx}] -> {title!r}")
        self.content = "queue"
        self.track = {"title": title, "artist": "Q", "album": "",
                      "album_art_uri": None,
                      "uri": "x-sonos-spotify:spotify%3atrack%3aFAKEQ",
                      "position": "0:00:03", "duration": "0:03:00"}
        self._paused = False

    def pause(self):
        ev(f"PAUSE (state was {self._state()})")
        if self._state() in ("PLAYING", "TRANSITIONING"):
            self._paused = True
        else:
            raise Exception("UPnP Error 701")

    def play(self):
        ev(f"PLAY (content={self.content}, state={self._state()})")
        self._paused = False

    def seek(self, pos):
        ev(f"SEEK {pos}")


FAKE = FakeSpeaker()


def install_soco_stub():
    soco = types.ModuleType("soco")
    soco.SoCo = lambda ip: FAKE
    soco.discover = lambda timeout=3: [FAKE]
    plugins = types.ModuleType("soco.plugins")
    sharelink = types.ModuleType("soco.plugins.sharelink")

    class ShareLinkPlugin:
        def __init__(self, coord):
            self.coord = coord

        def add_share_link_to_queue(self, link):
            ev(f"SHARELINK QUEUE {link[:50]}")
            self.coord.queue.append(
                {"uri": "x-rincon-cpcontainer:1006206c", "link": link})
            return len(self.coord.queue) - 1

    sharelink.ShareLinkPlugin = ShareLinkPlugin
    plugins.sharelink = sharelink
    soco.plugins = plugins
    sys.modules["soco"] = soco
    sys.modules["soco.plugins"] = plugins
    sys.modules["soco.plugins.sharelink"] = sharelink


def write_wav(path, seconds=1.6):
    rate = 22050
    frames = b"".join(struct.pack("<h", 9000) for _ in range(int(rate * seconds)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(frames)
    return Path(path)


def post(path, body=None):
    req = urllib.request.Request(
        f"http://127.0.0.1:8799{path}",
        data=json.dumps(body or {}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read() or b"{}")


def wait_for(desc, pred, timeout=25):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if pred():
            ev(f"ASSERT OK: {desc} ({time.time() - t0:.1f}s)")
            return True
        time.sleep(0.25)
    ev(f"ASSERT FAIL: {desc}")
    return False


def main():
    install_soco_stub()
    import app.announce as ann
    ann.generate_tts = lambda text, out: write_wav(out)
    _orig_speak = ann.speak_on_sonos

    def narrated_speak(text, volume=30, speaker_ip=None):
        ev(f"BRINA SAYS: {text!r}")
        return _orig_speak(text, volume=volume, speaker_ip=speaker_ip)

    ann.speak_on_sonos = narrated_speak
    import app.main as _main
    if hasattr(_main, "speak_on_sonos"):
        _main.speak_on_sonos = narrated_speak
    _orig_pfq = FakeSpeaker.play_from_queue

    def narrated_pfq(self, idx):
        _orig_pfq(self, idx)
        ev(f"MUSIC PLAYING: {self.track['title']!r} (vol {self.volume})")

    FakeSpeaker.play_from_queue = narrated_pfq
    import app.adapters.sonos as sonos_ad
    sonos_ad._speak_live = lambda speaker: ev(
        "BRINA SAYS: 'All systems online. Welcome home, Shravan. How can I help?' (greeting)")

    import uvicorn
    from app.main import app
    cfg = uvicorn.Config(app, host="127.0.0.1", port=8799, log_level="error")
    server = uvicorn.Server(cfg)
    th = threading.Thread(target=server.run, daemon=True)
    th.start()
    for _ in range(60):
        try:
            with urllib.request.urlopen("http://127.0.0.1:8799/api/health", timeout=2):
                break
        except Exception:
            time.sleep(0.5)
    ev("SERVER UP -- fake starts as a CONNECT session playing 'His Song', queue EMPTY")
    results = []

    # 1. POWER over his Connect music -- wait for the greeting
    # thread to finish, THEN judge: his song must be PLAYING
    # again, not a dark speaker sitting on a stopped line file.
    post("/api/system/activate", {"device_id": "sonos:RINCON_FAKE"})
    time.sleep(6)
    ok = wait_for("after Power: 'His Song' PLAYING again (not dark)",
                  lambda: FAKE._state() == "PLAYING"
                  and FAKE.track["title"] == "His Song", timeout=10)
    results.append(("power hands his Connect music back", ok))

    # 2. RELAX: line in full, then the playlist
    post("/api/room-modes/relax/activate")
    ok = wait_for("Relax playlist playing (But Me)",
                  lambda: FAKE.content == "queue" and FAKE.track["title"] == "But Me")
    results.append(("relax: line then playlist", ok))
    results.append(("playlists start shuffled",
                    FAKE.play_mode == "SHUFFLE_NOREPEAT"))

    # 3. WORKOUT: line in full, then the rap playlist
    post("/api/room-modes/workout/activate")
    ok = wait_for("Workout playlist playing (One Step Closer)",
                  lambda: FAKE.content == "queue" and FAKE.track["title"] == "One Step Closer")
    results.append(("workout: line then rap playlist", ok))

    # 4. WORK: line + question, then Yes -> deep coding playlist
    post("/api/room-modes/work/activate")
    time.sleep(4)
    post("/api/room-modes/work/answer", {"answer": "yes"})
    ok = wait_for("Work answer: deep coding playlist playing",
                  lambda: FAKE.content == "queue" and FAKE.track["title"] == "Deep Focus")
    results.append(("work: question then deep coding playlist on Yes", ok))

    # 5. SLEEP: line then rain (the sandbox blocks binding the
    # rain file server -- EPERM -- though it works on his Mac;
    # the fake never fetches the file, so pre-claim the server)
    import app.sonos_programs as _prog
    _prog._rain_server_started = True
    # sandbox also blocks the UDP route-probe to the fake IP --
    # the fake never fetches the file, so hand back the URL
    _prog._rain_url = lambda ip: "http://127.0.0.1:8767/brina_rain.wav"
    post("/api/room-modes/sleep/activate")
    ok = wait_for("Sleep rain playing",
                  lambda: FAKE.content == "rain" and FAKE._state() == "PLAYING")
    results.append(("sleep: line then rain", ok))

    # 6. OFF
    post("/api/room-modes/off/activate")
    ok = wait_for("Off: nothing playing",
                  lambda: FAKE._state() != "PLAYING", timeout=12)
    results.append(("off: room quiet", ok))

    # choreography endpoint: the last mode reports itself ready
    def _status_ready():
        try:
            with urllib.request.urlopen(
                    "http://127.0.0.1:8799/api/room-modes/status", timeout=5) as r:
                st = json.loads(r.read() or b"{}")
            return st.get("mode") == "off" and st.get("stage") == "ready"
        except Exception:
            return False
    ok = wait_for("status endpoint: off/ready", _status_ready, timeout=15)
    results.append(("status endpoint narrates the room", ok))

    server.should_exit = True
    print("\n===== TEXT ROOM TRANSCRIPT (paste this whole block to Remy) =====")
    print("\n".join(EVENTS))
    print("\n===== TEXT ROOM RESULTS =====")
    for name, ok in results:
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    return 0 if all(ok for _, ok in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
