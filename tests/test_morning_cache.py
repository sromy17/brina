import asyncio, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import app.main as main
import app.morning as morning


def test_morning_endpoint_serves_cache(monkeypatch=None):
    calls = {"n": 0}

    def fake_build(status, np):
        calls["n"] += 1
        return {"greeting": "Good morning", "n": calls["n"]}

    orig_build = morning.build_morning
    orig_np = main._now_playing
    orig_asm = main._maybe_auto_assemble
    morning.build_morning = fake_build
    main._now_playing = lambda: {"title": "Song"}
    main._maybe_auto_assemble = lambda *a, **k: False
    main._MORNING_PAYLOAD_CACHE.update({"at": 0.0, "payload": None})
    try:
        one = asyncio.run(main.get_morning("phone"))
        two = asyncio.run(main.get_morning("phone"))
        assert calls["n"] == 1           # second poll hit the cache
        assert two["now_playing"] == {"title": "Song"}  # but stays fresh
        main._MORNING_PAYLOAD_CACHE["at"] = 0.0  # workout-style bust
        three = asyncio.run(main.get_morning("phone"))
        assert calls["n"] == 2 and three["n"] == 2
    finally:
        morning.build_morning = orig_build
        main._now_playing = orig_np
        main._maybe_auto_assemble = orig_asm
        main._MORNING_PAYLOAD_CACHE.update({"at": 0.0, "payload": None})


if __name__ == "__main__":
    test_morning_endpoint_serves_cache()
    print("test_morning_cache: PASS")
