"""Shared device model.

Every real brand (Hue, Kasa, LIFX...) gets translated into THIS shape.
Your frontend and your scenes only ever talk to this model, never to a
brand directly. That is the whole trick to a home app that scales.
"""
from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class DeviceType(str, Enum):
    LIGHT = "light"
    SPEAKER = "speaker"


class LightState(BaseModel):
    on: bool = False
    # 0-100 in YOUR app everywhere. Adapters convert to the brand's scale
    # (Hue uses 1-254, Kasa uses 0-100, etc.) at the edge.
    brightness: int = Field(default=100, ge=0, le=100)
    # 2700 = warm, 4000 = neutral, 6500 = daylight. Optional: not all bulbs do it.
    color_temp_k: Optional[int] = Field(default=None, ge=2200, le=6500)
    # [r, g, b] each 0-255. Optional: not all bulbs do colour.
    rgb: Optional[list[int]] = Field(default=None, min_length=3, max_length=3)


class SpeakerState(BaseModel):
    playing: bool = False
    volume: int = Field(default=30, ge=0, le=100)
    current_track: Optional[str] = None
    artist: Optional[str] = None
    album: Optional[str] = None
    art_uri: Optional[str] = None


class Device(BaseModel):
    id: str                      # e.g. "mock:living-room-lamp" / "hue:3"
    name: str
    room: str
    type: DeviceType
    adapter: str                 # "mock" | "hue" | "kasa" | "sonos"
    light: Optional[LightState] = None
    speaker: Optional[SpeakerState] = None


class LightUpdate(BaseModel):
    """What a client is allowed to change about a light."""
    on: Optional[bool] = None
    brightness: Optional[int] = Field(default=None, ge=0, le=100)
    color_temp_k: Optional[int] = Field(default=None, ge=2200, le=6500)
    rgb: Optional[list[int]] = Field(default=None, min_length=3, max_length=3)


class VolumeUpdate(BaseModel):
    volume: int = Field(ge=0, le=100)
