"""Morning wake tests: the fire gate (day/time/once/enabled)
and the assembly order (Home -> launch -> greeting -> brief),
with the Roku and the server stubbed at the seams."""
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import morning_wake as mw


def main():
    cfg = {"enabled": True, "time": "07:00",
           "days": ["Mon", "Tue", "Wed", "Thu", "Fri"],
           "channel": "dev", "brief": True}
    mon_659 = datetime(2026, 11, 30, 6, 59)   # a Monday
    mon_700 = datetime(2026, 11, 30, 7, 0)
    sat_700 = datetime(2026, 12, 5, 7, 0)     # a Saturday
    assert mw.should_fire(mon_700, cfg, "") is True
    assert mw.should_fire(mon_659, cfg, "") is False
    assert mw.should_fire(sat_700, cfg, "") is False
    assert mw.should_fire(mon_700, cfg, "2026-11-30") is False
    assert mw.should_fire(mon_700, {**cfg, "enabled": False}, "") is False

    calls = []

    class FakeRoku:
        @staticmethod
        def keypress(key): calls.append(f"keypress:{key}")

        @staticmethod
        def launch(app): calls.append(f"launch:{app}")

    log = mw.fire_sequence(
        cfg, FakeRoku,
        lambda path: calls.append(f"post:{path}"),
        lambda s: calls.append(f"sleep:{s}"))
    assert calls == [
        "keypress:Home", "sleep:2.5", "launch:dev",
        "post:/api/system/activate", "sleep:8",
        "post:/api/brief/speak",
    ], calls
    assert all(line.startswith("OK") for line in log), log

    # A dead Roku must not stop the spoken half of the morning.
    class DeadRoku:
        @staticmethod
        def keypress(key): raise RuntimeError("no route")

        @staticmethod
        def launch(app): raise RuntimeError("no route")

    calls.clear()
    log = mw.fire_sequence(cfg, DeadRoku,
                           lambda path: calls.append(f"post:{path}"),
                           lambda s: None)
    assert "post:/api/brief/speak" in calls, calls
    assert sum(1 for line in log if line.startswith("FAIL")) == 2, log

    print("MORNING WAKE PASS: gate + assembly order + dead-Roku grace")


if __name__ == "__main__":
    main()
