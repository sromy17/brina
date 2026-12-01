"""Tuya adapter mapping tests with a fake TinyTuya bulb:
app-scale values (0-100 %, Kelvin) must land on the bulb in
Tuya scale (10-1000 bright, 0-1000 temp) and back."""
import asyncio
import json
import sys
import tempfile
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

CALLS = []


class FakeBulb:
    def __init__(self, dev_id, ip, key, version=3.3):
        self.dps = {"1": True, "2": "white", "3": 505, "4": 500}

    def set_socketPersistent(self, v):
        pass

    def status(self):
        return {"dps": dict(self.dps)}

    def turn_on(self):
        CALLS.append("on")

    def turn_off(self):
        CALLS.append("off")

    def set_brightness(self, v):
        CALLS.append(("bright", v))

    def set_colourtemp(self, v):
        CALLS.append(("temp", v))

    def set_colour(self, r, g, b):
        CALLS.append(("colour", (r, g, b)))


def main():
    stub = types.ModuleType("tinytuya")
    stub.BulbDevice = FakeBulb
    sys.modules["tinytuya"] = stub

    from app.adapters.tuya import TuyaAdapter
    from app.models import LightUpdate

    cfg = [{"slug": "tall-lamp", "name": "Tall Lamp",
            "device_id": "bf123", "ip": "10.0.0.5",
            "local_key": "secret", "version": 3.3}]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cfg, f)
        path = f.name

    async def run():
        ad = TuyaAdapter(path)
        devs = await ad.list_devices()
        assert len(devs) == 1 and devs[0].id == "tuya:tall-lamp", devs
        st = devs[0].light
        assert st.on and st.brightness == 50, st          # 505 -> 50%
        assert st.color_temp_k == 4600, st                # 500 -> 4600K
        await ad.set_light("tuya:tall-lamp", LightUpdate(
            on=False, brightness=25, color_temp_k=2700, rgb=[255, 0, 0]))
        assert CALLS[0] == "off", CALLS
        assert ("bright", 258) in CALLS, CALLS            # 25% -> 258
        assert ("temp", 0) in CALLS, CALLS                # 2700K -> 0
        assert ("colour", (255, 0, 0)) in CALLS, CALLS
        print("TUYA ADAPTER PASS:", CALLS)

    asyncio.run(run())


if __name__ == "__main__":
    main()
