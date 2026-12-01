"""Tuya WiFi bulbs (Feit Electric) via TinyTuya -- LOCAL control.

His Feit A19s are Tuya devices under the label (Nov 4, 2026).
TinyTuya speaks the LAN protocol directly to each bulb: no
cloud round-trip, no hub. Each bulb needs three facts from the
one-time pairing ritual (Smart Life app + the TinyTuya wizard
against a free Tuya IoT project): device id, LAN ip, local key.
They live in ~/.brina/tuya_devices.json (same off-repo pattern
as the Spotify token) shaped as:

    [{"slug": "tall-lamp", "name": "Tall Lamp",
      "device_id": "...", "ip": "10.5.1.x",
      "local_key": "...", "version": 3.3}]

A missing file or missing library skips the adapter with a log
line -- the rest of the house never notices.

Tuya DP map (standard bulb scheme): 1=switch, 2=mode,
3=bright (10-1000), 4=temp (0-1000 over 2700-6500K), 5=colour.
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

from ..models import Device, DeviceType, LightState, LightUpdate
from .base import Adapter

TEMP_MIN, TEMP_MAX = 2700, 6500


def _pct_to_bright(pct: int) -> int:
    return round(10 + (pct / 100) * 990)


def _bright_to_pct(v: int) -> int:
    return max(0, min(100, round((v - 10) / 990 * 100)))


def _k_to_temp(k: int) -> int:
    return round((k - TEMP_MIN) / (TEMP_MAX - TEMP_MIN) * 1000)


def _temp_to_k(v: int) -> int:
    return round(TEMP_MIN + (v / 1000) * (TEMP_MAX - TEMP_MIN))


class TuyaAdapter(Adapter):
    name = "tuya"

    def __init__(self, config_path: str) -> None:
        try:
            import tinytuya  # noqa: F401
        except ImportError as e:
            raise RuntimeError(
                "Install tinytuya first: pip install -r requirements-real.txt") from e
        self._configs = {}
        for entry in json.loads(Path(config_path).read_text()):
            device_id = f"tuya:{entry['slug']}"
            self._configs[device_id] = entry

    def _bulb(self, device_id: str):
        import tinytuya

        cfg = self._configs[device_id]
        bulb = tinytuya.BulbDevice(
            cfg["device_id"], cfg["ip"], cfg["local_key"],
            version=float(cfg.get("version", 3.3)))
        bulb.set_socketPersistent(False)
        return bulb

    def _to_device(self, device_id: str, status: dict) -> Device:
        cfg = self._configs[device_id]
        dps = (status or {}).get("dps") or {}
        light = LightState(
            on=bool(dps.get("1", False)),
            brightness=_bright_to_pct(int(dps.get("3", 1000))),
            color_temp_k=_temp_to_k(int(dps.get("4", 0))),
        )
        return Device(id=device_id, name=cfg.get("name") or device_id,
                      room="Bedroom", type=DeviceType.LIGHT,
                      adapter="tuya", light=light)

    async def list_devices(self) -> list[Device]:
        out = []
        for device_id in self._configs:
            bulb = self._bulb(device_id)
            status = await asyncio.to_thread(bulb.status)
            out.append(self._to_device(device_id, status))
        return out

    async def set_light(self, device_id: str, update: LightUpdate) -> Device:
        if device_id not in self._configs:
            raise KeyError(device_id)
        bulb = self._bulb(device_id)

        def _apply():
            if update.on is not None:
                bulb.turn_on() if update.on else bulb.turn_off()
            if update.brightness is not None:
                bulb.set_brightness(_pct_to_bright(update.brightness))
            if update.color_temp_k is not None:
                bulb.set_colourtemp(_k_to_temp(update.color_temp_k))
            if update.rgb is not None:
                bulb.set_colour(*update.rgb)
            return bulb.status()

        status = await asyncio.to_thread(_apply)
        return self._to_device(device_id, status)
