"""Scenes = one tap that sets several devices at once.
This is where a home app stops being a remote control and starts
feeling smart. Edit these to taste -- keys are device *name fragments*
matched case-insensitively, so scenes survive switching mock -> real.
"""
from __future__ import annotations

SCENES: dict[str, dict] = {
    "movie": {
        "label": "Movie",
        "lights": [
            {"match": "living room", "on": True, "brightness": 20, "color_temp_k": 2700},
            {"match": "filament", "on": False},
            {"match": "kitchen", "on": False},
            {"match": "desk", "on": False},
        ],
        "speakers": [{"match": "sonos", "volume": 45}],
    },
    "work": {
        "label": "Work / Focus",
        "lights": [
            {"match": "desk", "on": True, "brightness": 90},
            {"match": "living room", "on": True, "brightness": 70, "color_temp_k": 4000},
            {"match": "kitchen", "on": True, "brightness": 100, "color_temp_k": 4000},
        ],
        "speakers": [{"match": "sonos", "volume": 20}],
    },
    "morning": {
        "label": "Morning",
        "lights": [
            {"match": "filament", "on": True, "brightness": 80, "color_temp_k": 4000},
            {"match": "living room", "on": True, "brightness": 90, "color_temp_k": 4000},
            {"match": "kitchen", "on": True, "brightness": 100, "color_temp_k": 4000},
        ],
        "speakers": [],
    },
    "all_off": {
        "label": "All Off",
        "lights": [{"match": "", "on": False}],  # empty match = every light
        "speakers": [{"match": "sonos", "pause": True}],
    },
}
