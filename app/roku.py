"""Roku control -- the Roku's local control channel (ECP).

Built Nov 5, 2026 (Session 5). His Roku Ultra (model 4670RW)
sits on the monitor's HDMI 2 and never stops broadcasting --
which is why the monitor kept squatting on the fish screensaver
instead of falling back to the laptop on HDMI 1. This module is
BRINA's hand on the Roku's power button:

    Work mode  -> Roku OFF -> its signal dies -> the monitor's
                  auto-detection falls back to the laptop.
    Relax mode -> Roku ON  -> aquarium duty, on purpose.

ECP is plain HTTP on the LAN, port 8060: POST /keypress/<Key>
presses a remote key, GET /query/device-info reports state.
No cloud, no Roku account, nothing leaves the apartment
network. The Roku's address comes from the ROKU_IP environment
variable at server launch -- it is never written into code
(the presence-watch rule: addresses live in env, not files).

Prereq on the Roku itself: Settings -> System -> Advanced
system settings -> Control by mobile apps -> Network access
must be "Enabled" (the "Limited" setting blocks keypresses,
including power).
"""
from __future__ import annotations

import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

from .config import settings

PORT = 8060
TIMEOUT = 3.0

# The remote keys BRINA is allowed to send. Power and transport
# are the product; the rest cost nothing and serve the Voice
# Remote build (#8) later.
KEYS = {
    "PowerOn", "PowerOff", "Home", "Play", "Rev", "Fwd",
    "Select", "Up", "Down", "Left", "Right", "Back",
    "InstantReplay", "Info", "Search",
    "VolumeUp", "VolumeDown", "VolumeMute",
}


class RokuError(RuntimeError):
    pass


def configured() -> bool:
    return bool(settings.roku_ip)


def _url(path: str) -> str:
    if not settings.roku_ip:
        raise RokuError("ROKU_IP is not set -- launch the server with it")
    return f"http://{settings.roku_ip}:{PORT}{path}"


def _request(method: str, path: str) -> bytes:
    req = urllib.request.Request(_url(path), method=method)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.read()
    except (urllib.error.URLError, OSError) as e:
        raise RokuError(
            f"Roku not reachable at {settings.roku_ip}:{PORT} "
            f"({e}) -- same WiFi? awake?") from e


def keypress(key: str) -> None:
    if key not in KEYS:
        raise RokuError(f"Unknown Roku key: {key!r}")
    _request("POST", f"/keypress/{key}")


def launch(app_id: str = "dev") -> None:
    """ECP channel launch (POST /launch/<id>). The sideloaded
    developer channel's id is 'dev'. Launching is also a WAKE
    action: Roku's own guidance is that a key press wakes the
    player and restores the picture -- and unlike PowerOn
    (a TV-control command his 4670RW ignores), launch and
    keypress act on the player itself."""
    _request("POST", f"/launch/{app_id}")


def power_on() -> None:
    keypress("PowerOn")


def power_off() -> None:
    keypress("PowerOff")


def home() -> None:
    keypress("Home")


def play_pause() -> None:
    """ECP's Play key toggles play/pause, like the remote."""
    keypress("Play")


def device_info() -> dict:
    """The useful slice of /query/device-info."""
    root = ET.fromstring(_request("GET", "/query/device-info"))
    out = {}
    for tag in ("model-name", "model-number", "power-mode",
                "friendly-device-name"):
        el = root.find(tag)
        if el is not None and el.text:
            out[tag.replace("-", "_")] = el.text.strip()
    return out


def is_on() -> bool:
    """Best-effort power state. A Roku in standby still answers
    ECP; its power-mode says which side of sleep it is on."""
    try:
        return device_info().get("power_mode") == "PowerOn"
    except RokuError:
        return False


def apply(action: str | None) -> tuple[bool, str]:
    """Mode hook: 'on' / 'off' / None. NEVER raises -- a dead
    Roku must not take a whole room mode down with it (the
    one-dead-brand rule from the device registry)."""
    if not action:
        return False, "no Roku step in this mode"
    if not configured():
        return False, "Roku step skipped: ROKU_IP not set at launch"
    try:
        if action == "off":
            power_off()
            return True, "Roku powered off (monitor falls back to the laptop)"
        if action == "on":
            power_on()
            return True, "Roku powered on"
        return False, f"unknown Roku action: {action!r}"
    except RokuError as e:
        return False, f"Roku step skipped: {e}"
