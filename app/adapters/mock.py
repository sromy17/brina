"""Fake devices that live in memory. This is the default so you can
build/test the entire app -- UI, scenes, API -- with zero hardware.
State resets when the server restarts.
"""
from __future__ import annotations

import copy

from ..models import Device, DeviceType, LightState, LightUpdate, SpeakerState
from .base import Adapter


def _seed() -> dict[str, Device]:
    # Modelled on Shravan's actual lamps from his Nov 3 photos:
    # all standard E26 screw-in, NON-smart bulbs in table lamps
    # (1x frosted globe, 1x clear filament globe). In mock mode we
    # pretend a smart plug / smart bulb is already fitted. In real
    # mode those lamps will show up via the Kasa or Hue adapter.
    devices = [
        Device(id="mock:living-room-lamp", name="Table Lamp - Frosted Globe", room="Living Room",
               type=DeviceType.LIGHT, adapter="mock",
               light=LightState(on=True, brightness=80, color_temp_k=2700)),
        Device(id="mock:filament-lamp", name="Table Lamp - Filament Globe", room="Bedroom",
               type=DeviceType.LIGHT, adapter="mock",
               light=LightState(on=False, brightness=60, color_temp_k=2700)),
        Device(id="mock:desk-led", name="Desk LED Strip", room="Office",
               type=DeviceType.LIGHT, adapter="mock",
               light=LightState(on=False, brightness=60, rgb=[180, 120, 255])),
        Device(id="mock:kitchen-ceiling", name="Kitchen Ceiling", room="Kitchen",
               type=DeviceType.LIGHT, adapter="mock",
               light=LightState(on=True, brightness=100, color_temp_k=4000)),
        Device(id="mock:living-room-sonos", name="Living Room Sonos", room="Living Room",
               type=DeviceType.SPEAKER, adapter="mock",
               speaker=SpeakerState(playing=False, volume=30, current_track=None)),
    ]
    return {d.id: d for d in devices}


class MockAdapter(Adapter):
    name = "mock"

    def __init__(self) -> None:
        self._devices = _seed()

    async def list_devices(self) -> list[Device]:
        return [copy.deepcopy(d) for d in self._devices.values()]

    def _get(self, device_id: str) -> Device:
        if device_id not in self._devices:
            raise KeyError(device_id)
        return self._devices[device_id]

    async def set_light(self, device_id: str, update: LightUpdate) -> Device:
        device = self._get(device_id)
        if device.light is None:
            raise ValueError(f"{device_id} is not a light")
        data = update.model_dump(exclude_unset=True)
        device.light = device.light.model_copy(update=data)
        if data.get("brightness") is not None and device.light.on is False and "on" not in data:
            device.light.on = True  # moving a slider implies "on", like real apps do
        return copy.deepcopy(device)

    async def play(self, device_id: str) -> Device:
        device = self._get(device_id)
        device.speaker.playing = True
        device.speaker.current_track = device.speaker.current_track or "(mock track)"
        return copy.deepcopy(device)

    async def pause(self, device_id: str) -> Device:
        device = self._get(device_id)
        device.speaker.playing = False
        return copy.deepcopy(device)

    async def set_volume(self, device_id: str, volume: int) -> Device:
        device = self._get(device_id)
        device.speaker.volume = volume
        return copy.deepcopy(device)
