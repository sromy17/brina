"""Spotify Connect playback -- BRINA's route B for music.

Route A (handing a spotify: URI to the speaker) needs Spotify
linked as a Sonos service; on Shravan's Sonos app that section
wasn't even findable (Nov 3, 2026). Route B skips it: BRINA holds
HIS Spotify account's token (one-time OAuth, see
scripts/spotify_auth.py) and uses the Web API to tell Spotify
"play this playlist on the Bedroom speaker" -- the Sonos is a
Spotify Connect device on his account, so it obeys.

Credentials + tokens live ONLY in ~/.brina/spotify.json on his
Mac (file perms 600), created by the auth script. Nothing about
them is ever in this repo.
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

CONFIG = Path.home() / ".brina" / "spotify.json"
API = "https://api.spotify.com/v1"


def available() -> bool:
    return CONFIG.exists()


def _load() -> dict:
    return json.loads(CONFIG.read_text())


def _save(cfg: dict) -> None:
    CONFIG.write_text(json.dumps(cfg))
    CONFIG.chmod(0o600)


def _access_token(cfg: dict) -> str:
    if cfg.get("access_token") and cfg.get("expires_at", 0) > time.time() + 60:
        return cfg["access_token"]
    body = urllib.parse.urlencode({
        "grant_type": "refresh_token",
        "refresh_token": cfg["refresh_token"],
        "client_id": cfg["client_id"],
        "client_secret": cfg["client_secret"],
    }).encode()
    req = urllib.request.Request(
        "https://accounts.spotify.com/api/token", data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.load(r)
    cfg["access_token"] = data["access_token"]
    cfg["expires_at"] = time.time() + data.get("expires_in", 3600)
    if data.get("refresh_token"):
        cfg["refresh_token"] = data["refresh_token"]
    _save(cfg)
    return cfg["access_token"]


def _call(method: str, path: str, token: str, payload: dict | None = None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        API + path, data=data, method=method,
        headers={"Authorization": f"Bearer {token}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        raw = r.read()
        return json.loads(raw) if raw else {}


def play(context_uri: str, device_name: str = "Bedroom") -> tuple[bool, str]:
    """Start a playlist/album on the named Connect device.
    Returns (ok, human_message) -- failures are explainable, and
    the common one (speaker not visible to Spotify yet) has a
    one-time fix: pick the speaker once in the Spotify app's
    Connect picker so the account learns it exists."""
    try:
        cfg = _load()
        token = _access_token(cfg)
        devices = _call("GET", "/me/player/devices", token).get("devices", [])
        target = next(
            (d for d in devices if device_name.lower() in d.get("name", "").lower()),
            None)
        if target is not None:
            known = cfg.setdefault("known_devices", {})
            if known.get(device_name.lower()) != target["id"]:
                known[device_name.lower()] = target["id"]
                _save(cfg)
        if target is None:
            # Sonos speakers vanish from the device list while idle
            # (verified Nov 3, 2026: visible at 19:28 mid-playback,
            # gone at 19:32 idle). Spotify still accepts a play call
            # aimed at a REMEMBERED device id -- that call wakes the
            # speaker. Seeded once via BRINA_SPOTIFY_DEVICE_ID, then
            # self-maintained in known_devices.
            import os
            known_id = (cfg.get("known_devices") or {}).get(
                device_name.lower()) or os.environ.get(
                "BRINA_SPOTIFY_DEVICE_ID")
            if known_id:
                try:
                    _call("PUT", f"/me/player/play?device_id={known_id}",
                          token, {"context_uri": context_uri})
                    import time as _t
                    _t.sleep(2.5)
                    state = _call("GET", "/me/player", token)
                    dev = (state or {}).get("device") or {}
                    if dev.get("id") == known_id and state.get("is_playing"):
                        known = cfg.setdefault("known_devices", {})
                        known[device_name.lower()] = known_id
                        _save(cfg)
                        return True, f"playing on {dev.get('name')} (woke it)"
                except Exception:
                    pass  # fall through to the plain can't-see report
            names = ", ".join(d.get("name", "?") for d in devices) or "none"
            return False, (f"Spotify can't see '{device_name}' yet "
                           f"(visible: {names}). Open Spotify on your phone, "
                           "tap the Connect icon, pick Bedroom once, then retry.")
        _call("PUT",
              f"/me/player/play?device_id={target['id']}",
              token, {"context_uri": context_uri})
        import time as _t
        _t.sleep(1.5)
        state = _call("GET", "/me/player", token)
        dev = (state or {}).get("device") or {}
        if dev.get("id") != target["id"] or not state.get("is_playing"):
            return False, ("Spotify said ok but playback did not land "
                           f"on {target.get('name')} (state: "
                           f"{dev.get('name')}, playing={state.get('is_playing')})")
        return True, f"playing on {target.get('name')}"
    except Exception as e:
        return False, f"Spotify Connect failed: {e}"


def _device_id(cfg: dict, token: str, device_name: str):
    """Resolve a Connect device id: live list first, then the
    remembered id, then the env seed."""
    import os
    try:
        devs = _call("GET", "/me/player/devices", token).get("devices", [])
    except Exception:
        devs = []
    for d in devs:
        if device_name.lower() in (d.get("name") or "").lower():
            known = cfg.setdefault("known_devices", {})
            if known.get(device_name.lower()) != d["id"]:
                known[device_name.lower()] = d["id"]
                _save(cfg)
            return d["id"]
    return (cfg.get("known_devices") or {}).get(
        device_name.lower()) or os.environ.get("BRINA_SPOTIFY_DEVICE_ID")


def sonos_uri_to_spotify(uri: str | None) -> str | None:
    """'x-sonos-spotify:spotify%3atrack%3aABC...' -> 'spotify:track:ABC'."""
    if not uri:
        return None
    import re
    import urllib.parse
    m = re.search(r"spotify:(track|album|playlist|episode):[A-Za-z0-9]+",
                  urllib.parse.unquote(uri))
    return m.group(0) if m else None


def resume(device_name: str = "Bedroom",
           fallback_uri: str | None = None) -> tuple[bool, str]:
    """Resume Spotify playback on the speaker VIA CONNECT.

    Why this exists (Nov 3, 2026): an announcement takes the
    speaker over with play_uri; the old restore then tried to
    resume the Spotify track the same way -- which is the dead
    804 route -- leaving the speaker STOPPED on the announcement
    file and the cloud session orphaned. Resuming through the
    Web API (transfer + play) is the way back."""
    try:
        cfg = _load()
        token = _access_token(cfg)
        device_id = _device_id(cfg, token, device_name)
        if not device_id:
            return False, "no device id known for resume"
        import time as _t

        def _landed() -> bool:
            state = _call("GET", "/me/player", token) or {}
            dev = state.get("device") or {}
            return dev.get("id") == device_id and bool(state.get("is_playing"))

        try:
            _call("PUT", f"/me/player/play?device_id={device_id}", token)
        except Exception:
            pass
        _t.sleep(2)
        if _landed():
            return True, "resumed via Connect"
        if fallback_uri:
            payload = ({"uris": [fallback_uri]}
                       if fallback_uri.split(":")[1] in ("track", "episode")
                       else {"context_uri": fallback_uri})
            _call("PUT", f"/me/player/play?device_id={device_id}",
                  token, payload)
            _t.sleep(2.5)
            if _landed():
                return True, "restarted via Connect from the track"
        return False, "resume did not land"
    except Exception as e:
        return False, f"resume failed: {e}"
