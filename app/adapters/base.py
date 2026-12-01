"""The adapter contract. To support a new brand, write one class that
implements these methods and register it in app/main.py. Nothing else
in the app has to change.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from ..models import Device, LightUpdate


class Adapter(ABC):
    name: str = "base"

    @abstractmethod
    async def list_devices(self) -> list[Device]:
        ...

    @abstractmethod
    async def set_light(self, device_id: str, update: LightUpdate) -> Device:
        ...

    async def play(self, device_id: str) -> Device:  # speakers only
        raise NotImplementedError(f"{self.name} does not control speakers")

    async def pause(self, device_id: str) -> Device:
        raise NotImplementedError(f"{self.name} does not control speakers")

    async def set_volume(self, device_id: str, volume: int) -> Device:
        raise NotImplementedError(f"{self.name} does not control speakers")
