"""TP-Link Kasa bulbs and plugs via python-kasa -- local control.

Good fit for lamps: put a dumb lamp on a Kasa smart plug and it becomes
an on/off 'light' in this app, or use Kasa bulbs for brightness/colour.
Discovery is a broadcast on your LAN, same rule as Sonos: the server
must run at home, on the same network as the devices.
"""
from __future__ import annotations

from ..models import Device, DeviceType, LightState, LightUpdate
from .base import Adapter


class KasaAdapter(Adapter):
    name = "kasa"

    def __init__(self, pinned_ips: str = "") -> None:
        try:
            import kasa  # noqa: F401
        except ImportError as e:
            raise RuntimeError("Install python-kasa first: pip install -r requirements-real.txt") from e
        self._pinned = [ip.strip() for ip in pinned_ips.split(",") if ip.strip()]

    async def _devices(self) -> dict[str, object]:
        from kasa import Discover
        found = {}
        if self._pinned:
            for ip in self._pinned:
                dev = await Discover.discover_single(ip)
                if dev is not None:
                    found[f"kasa:{ip}"] = dev
        else:
            discovered = await Discover.discover()
            for ip, dev in discovered.items():
                found[f"kasa:{ip}"] = dev
        return found

    @staticmethod
    def _to_device(device_id: str, dev) -> Device:
        # python-kasa 0.7+: features vary by model; be defensive.
        is_on = bool(getattr(dev, "is_on", False))
        brightness = 100
        try:
            brightness = int(dev.brightness)  # bulbs expose this, plugs don't
        except Exception:
            pass
        return Device(id=device_id, name=getattr(dev, "alias", None) or device_id,
                      room="Kasa", type=DeviceType.LIGHT, adapter="kasa",
                      light=LightState(on=is_on, brightness=brightness))

    async def list_devices(self) -> list[Device]:
        out = []
        for device_id, dev in (await self._devices()).items():
            await dev.update()
            out.append(self._to_device(device_id, dev))
        return out

    async def set_light(self, device_id: str, update: LightUpdate) -> Device:
        devices = await self._devices()
        if device_id not in devices:
            raise KeyError(device_id)
        dev = devices[device_id]
        await dev.update()
        if update.on is False:
            await dev.turn_off()
        else:
            await dev.turn_on()
            if update.brightness is not None:
                try:
                    await dev.set_brightness(update.brightness)
                except Exception:
                    pass  # plugs have no brightness; on/off is enough
        await dev.update()
        return self._to_device(device_id, dev)
