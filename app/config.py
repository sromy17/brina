"""Config from environment variables. Copy .env.example to .env and fill in
only the brands you actually own. With no .env at all, the app runs in
mock mode so you can build the whole UI before buying/connecting anything.
"""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class Settings:
    # "mock" (default, fake devices) or "real" (talk to hardware on your LAN)
    adapter_mode: str = os.getenv("ADAPTER_MODE", "mock")

    # Philips Hue Bridge (find its IP in the Hue app / your router)
    hue_bridge_ip: str = os.getenv("HUE_BRIDGE_IP", "")
    hue_api_key: str = os.getenv("HUE_API_KEY", "")

    # TP-Link Kasa: no key needed, devices are discovered on the LAN.
    # Optionally pin IPs as a comma-separated list if discovery is flaky.
    kasa_device_ips: str = os.getenv("KASA_DEVICE_IPS", "")

    # Roku (ECP, LAN port 8060): the address lives in the launch
    # environment only, never in code (Session 5, Nov 5, 2026).
    roku_ip: str = os.getenv("ROKU_IP", "")

    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))


settings = Settings()
