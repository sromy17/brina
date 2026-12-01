"""Philips Hue via the Bridge's local API (CLIP v1).

Why local: no cloud account, no internet, fast, and it keeps working
if Hue's servers go down. Requires the bridge IP + an API key (see
.env.example). Hue brightness is 1-254 and colour temp is in 'mireds'
(1,000,000 / Kelvin) -- the conversions live here and nowhere else.
"""
from __future__ import annotations

import httpx

from ..models import Device, DeviceType, LightState, LightUpdate
from .base import Adapter


def _pct_to_bri(pct: int) -> int:
    return max(1, min(254, round(pct / 100 * 254)))


def _bri_to_pct(bri: int) -> int:
    return round(bri / 254 * 100)


def _k_to_mired(k: int) -> int:
    return round(1_000_000 / k)


def _mired_to_k(mired: int) -> int:
    return round(1_000_000 / mired)


class HueAdapter(Adapter):
    name = "hue"

    def __init__(self, bridge_ip: str, api_key: str) -> None:
        if not bridge_ip or not api_key:
            raise ValueError("HUE_BRIDGE_IP and HUE_API_KEY are required for the Hue adapter")
        self._base = f"http://{bridge_ip}/api/{api_key}"

    async def _get_lights(self) -> dict:
        async with httpx.AsyncClient(timeout=5) as client:
            r = await client.get(f"{self._base}/lights")
            r.raise_for_status()
            return r.json()

    @staticmethod
    def _to_device(hue_id: str, raw: dict) -> Device:
        s = raw.get("state", {})
        light = LightState(
            on=bool(s.get("on")),
            brightness=_bri_to_pct(int(s.get("bri", 254))),
            color_temp_k=_mired_to_k(int(s["ct"])) if s.get("ct") else None,
        )
        return Device(id=f"hue:{hue_id}", name=raw.get("name", f"Hue {hue_id}"),
                      room="Hue",  # v1 API has no rooms in /lights; use /groups if you need them
                      type=DeviceType.LIGHT, adapter="hue", light=light)

    async def list_devices(self) -> list[Device]:
        lights = await self._get_lights()
        return [self._to_device(k, v) for k, v in lights.items()]

    async def set_light(self, device_id: str, update: LightUpdate) -> Device:
        hue_id = device_id.split(":", 1)[1]
        payload: dict = {}
        if update.on is not None:
            payload["on"] = update.on
        if update.brightness is not None:
            payload["bri"] = _pct_to_bri(update.brightness)
            payload.setdefault("on", True)
        if update.color_temp_k is not None:
            payload["ct"] = _k_to_mired(update.color_temp_k)
        # Note: colour (rgb -> xy) is intentionally left as a TODO for you.
        # Hue does not take RGB; it takes CIE xy. Converting properly is a
        # good first exercise -- see README > Exercises.
        async with httpx.AsyncClient(timeout=5) as client:
            r = await client.put(f"{self._base}/lights/{hue_id}/state", json=payload)
            r.raise_for_status()
        lights = await self._get_lights()
        return self._to_device(hue_id, lights[hue_id])
