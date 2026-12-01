"""Smoke tests in mock mode -- no hardware needed.
Run: pip install pytest httpx && pytest -q
"""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["mode"] == "mock"


def test_mock_devices_include_lamps_and_sonos():
    devices = client.get("/api/devices").json()
    types = {d["type"] for d in devices}
    assert "light" in types and "speaker" in types


def test_toggle_light():
    devices = client.get("/api/devices").json()
    light = next(d for d in devices if d["type"] == "light")
    before = light["light"]["on"]
    r = client.post(f"/api/lights/{light['id']}/toggle")
    assert r.status_code == 200
    assert r.json()["light"]["on"] == (not before)


def test_movie_scene():
    r = client.post("/api/scenes/movie/activate")
    assert r.status_code == 200
    assert r.json()["changed"] >= 1


def test_all_off_scene_turns_lights_off():
    client.post("/api/scenes/all_off/activate")
    devices = client.get("/api/devices").json()
    assert all(not d["light"]["on"] for d in devices if d["type"] == "light")


def test_room_modes_listed():
    modes = client.get("/api/room-modes").json()
    names = {m["name"] for m in modes}
    # v3 restructure (Nov 3 2026) had four modes; Workout was
    # added Nov 4-5, so the live contract is five (fixed Nov 6).
    assert names == {"work", "relax", "sleep", "off", "workout"}


def test_room_mode_is_honest_about_manual_steps():
    r = client.post("/api/room-modes/relax/activate")
    assert r.status_code == 200
    body = r.json()
    # The desk LED / lamps can NOT be automated yet -- the plan must say so
    assert body["manual_steps"], "relax mode should list manual steps"
    assert any("LED" in s or "underglow" in s for s in body["manual_steps"])
    # ...while the Sonos half really did execute against the mock speaker
    assert body["executed"], "relax mode should execute the Sonos steps"


def test_work_mode_respects_the_lamp_law():
    body = client.post("/api/room-modes/work/activate").json()
    steps = " ".join(body["manual_steps"])
    assert "Tall lamp" in steps  # the bright task light is Work's lamp
    assert "Bedside lamp + desk LED: OFF" in steps  # calm pair stays off


def test_sleep_mode_pairs_with_sonos_rain_fade():
    body = client.post("/api/room-modes/sleep/activate").json()
    assert body["sonos_program"] == "sleep_rain_fade"
    assert "RAIN" in body["sonos"]["content"]


def test_sonos_programs_shape():
    from app.sonos_programs import get_plan
    fade = get_plan("sleep_rain_fade")
    volumes = [s["volume"] for s in fade if s["action"] == "set_volume"]
    assert volumes == sorted(volumes, reverse=True), "fade must go down"
    assert fade[-1]["action"] == "pause"
    ramp = get_plan("wake_ramp")
    vols = [s["volume"] for s in ramp]
    assert vols == sorted(vols), "wake ramp must go up"


class _FakeSpeaker:
    """Stand-in for a SoCo speaker: same method names, no hardware."""

    def __init__(self):
        self.volume = 22
        self.playing = True
        self.uri = "spotify:track:example"
        self.position = "0:01:30"
        self.queue_items = ["a", "b"]
        self.calls = []

    def get_current_transport_info(self):
        return {"current_transport_state": "PLAYING" if self.playing else "PAUSED_PLAYBACK"}

    def get_current_track_info(self):
        return {"uri": self.uri, "position": self.position}

    def get_queue(self):
        return list(self.queue_items)

    def clear_queue(self):
        self.queue_items = []
        self.calls.append("clear")

    def add_to_queue(self, item):
        self.queue_items.append(item)

    def play_uri(self, uri):
        self.uri = uri
        self.calls.append(f"play_uri:{uri}")

    def seek(self, position):
        self.position = position

    def play(self):
        self.playing = True

    def pause(self):
        self.playing = False


def test_announcement_snapshot_and_restore_round_trip():
    from app.announce import restore_speaker, snapshot_speaker
    speaker = _FakeSpeaker()
    snap = snapshot_speaker(speaker)
    assert snap.volume == 22 and snap.was_playing and snap.track_uri == "spotify:track:example"
    # Simulate the announcement barging in
    speaker.volume = 40
    speaker.play_uri("http://mac.local:8765/announce.aiff")
    speaker.queue_items = []
    restore_speaker(speaker, snap)
    assert speaker.volume == 22
    assert speaker.uri == "spotify:track:example"
    assert speaker.position == "0:01:30"
    assert speaker.queue_items == ["a", "b"]
    assert speaker.playing is True


def test_announcement_plan_lists_the_pipeline():
    from app.announce import announcement_plan
    steps = announcement_plan("Call in five minutes")
    assert len(steps) == 6
    assert "Snapshot" in steps[0] and "Restore" in steps[-1]
