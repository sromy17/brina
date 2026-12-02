"""Morning auto-assembly (Dec 1, 2026): the Roku Morning
face's first poll of the morning fires the spoken assembly
by itself, once a day -- and the assembly can skip its
screen-wake steps when the screen is already awake."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.assembly import fire_assembly
import app.main as main
import app.morning as morning


class FakeRoku:
    def __init__(self): self.calls = []
    def keypress(self, k): self.calls.append(("keypress", k))
    def launch(self, app_id): self.calls.append(("launch", app_id))


def test_assembly_full_sequence_wakes_screen():
    roku, posts = FakeRoku(), []
    log = fire_assembly({"channel": "dev", "brief": True}, roku,
                        posts.append, lambda s: None)
    assert roku.calls == [("keypress", "Home"), ("launch", "dev")]
    assert posts == ["/api/morning/underlay", "/api/system/activate", "/api/brief/speak", "/api/morning/underlay/raise"]
    assert all(x.startswith("OK") for x in log)


def test_assembly_skips_wake_when_screen_already_up():
    roku, posts = FakeRoku(), []
    fire_assembly({"channel": "dev", "brief": False}, roku,
                  posts.append, lambda s: None, wake_screen=False)
    assert roku.calls == []                      # never exits the channel
    assert posts == ["/api/morning/underlay", "/api/system/activate"]  # music + voice, no brief


def test_auto_assemble_fires_once_a_day_for_roku(monkeypatch=None):
    import tempfile
    from pathlib import Path
    main._ASSEMBLY_STATE = Path(tempfile.mkdtemp()) / "assembly_state.json"
    fired = []
    main._AUTO_ASSEMBLY["date"] = None
    orig = morning.wake_config
    morning.wake_config = lambda: {"auto_assembly": True}
    try:
        assert main._maybe_auto_assemble("roku", {"is_morning": True}, fire=lambda: fired.append(1))
        assert not main._maybe_auto_assemble("roku", {"is_morning": True}, fire=lambda: fired.append(1))
        assert not main._maybe_auto_assemble("", {"is_morning": True}, fire=lambda: fired.append(1))
        assert not main._maybe_auto_assemble("roku", {"is_morning": False}, fire=lambda: fired.append(1))
        assert fired == [1]
        morning.wake_config = lambda: {"auto_assembly": False}
        main._AUTO_ASSEMBLY["date"] = None
        assert not main._maybe_auto_assemble("roku", {"is_morning": True}, fire=lambda: fired.append(1))
    finally:
        morning.wake_config = orig
        main._AUTO_ASSEMBLY["date"] = None
        main._ASSEMBLY_STATE = None


def test_daypart_gate_and_disk_persistence():
    import tempfile
    from pathlib import Path
    state = Path(tempfile.mkdtemp()) / "assembly_state.json"
    main._ASSEMBLY_STATE = state
    orig = morning.wake_config
    morning.wake_config = lambda: {"auto_assembly": True}
    try:
        main._AUTO_ASSEMBLY["date"] = None
        assert not main._maybe_auto_assemble("roku", {"daypart": "night"}, fire=lambda: None)
        assert main._maybe_auto_assemble("roku", {"daypart": "day"}, fire=lambda: None)
        # a server restart (memory cleared) must NOT re-fire:
        main._AUTO_ASSEMBLY["date"] = None
        assert not main._maybe_auto_assemble("roku", {"daypart": "morning"}, fire=lambda: None)
    finally:
        morning.wake_config = orig
        main._AUTO_ASSEMBLY["date"] = None
        main._ASSEMBLY_STATE = None


if __name__ == "__main__":
    test_assembly_full_sequence_wakes_screen()
    test_assembly_skips_wake_when_screen_already_up()
    test_auto_assemble_fires_once_a_day_for_roku()
    test_daypart_gate_and_disk_persistence()
    print("test_auto_assembly: PASS")
