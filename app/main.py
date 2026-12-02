"""Home Control -- FastAPI backend + a tiny web UI.

Run:
    pip install -r requirements.txt
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
Then open http://localhost:8000  (UI)  or  http://localhost:8000/docs  (API)

Design rule: routes -> registry -> adapter -> brand.
Routes never import a brand library. Adapters never know about HTTP.
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles

from .adapters.base import Adapter
from .adapters.mock import MockAdapter
from .config import settings
from .models import Device, LightUpdate, VolumeUpdate
from .room_modes import ROOM_MODES, build_plan
from .scenes import SCENES

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(title="BRINA", version="0.1.0")


@app.on_event("startup")
async def _warm_up():
    """Speed law (his repeated report, Nov 3, 2026): the first
    tap must be as fast as every tap. On boot, one background
    thread (1) runs Sonos discovery once so the adapter cache
    is hot, and (2) pre-renders every mode line + the greeting
    into the speech cache, so no tap ever waits on generation
    or discovery."""
    import threading as _t

    def _warm():
        try:
            for a in ADAPTERS.values():
                if hasattr(a, "_speakers"):
                    a._speakers()
        except Exception:
            pass
        try:
            import hashlib
            from pathlib import Path as _P

            from .announce import generate_tts
            lines = [m.get("speak") for m in ROOM_MODES.values()]
            lines.append(
                "All systems online. Welcome home, Shravan. "
                "How can I help?")
            lines.append(
                "All systems online. Good morning, Shravan. "
                "How can I help?")
            lines.append(
                "All systems online. Good afternoon, Shravan. "
                "How can I help?")
            for text in lines:
                if not text:
                    continue
                import os as _os2
                _voice = _os2.environ.get("KOKORO_VOICE", "af_heart")
                _speed = _os2.environ.get("KOKORO_SPEED", "0.90")
                cache = _P("/tmp") / (
                    "brina_line_"
                    + hashlib.sha1(
                        f"{_voice}:{_speed}:{text}".encode()).hexdigest()[:12]
                    + ".wav")
                if not cache.exists():
                    generate_tts(text, cache)
        except Exception:
            pass
        try:
            from .sonos_programs import ensure_rain_file
            ensure_rain_file()
        except Exception:
            pass
        try:
            from .brief import brief_data
            brief_data()  # first dashboard open must be instant

            def _keep_fresh():
                import time as _time
                while True:
                    _time.sleep(240)
                    try:
                        brief_data()
                    except Exception:
                        pass

            _t.Thread(target=_keep_fresh, daemon=True).start()
        except Exception:
            pass
        try:
            from .morning import build_morning
            import time as _time3

            def _warm_build():
                built = build_morning(_room_status, _now_playing())
                _MORNING_PAYLOAD_CACHE.update(
                    {"at": _time3.time(), "payload": built})

            _warm_build()  # warm every feed cache so the Roku's
            # first poll answers instantly (Dec 1, 2026: a cold
            # first poll took ~23s in his room)

            def _keep_morning_fresh():
                import time as _time2
                while True:
                    _time2.sleep(240)
                    try:
                        _warm_build()
                    except Exception:
                        pass

            _t.Thread(target=_keep_morning_fresh, daemon=True).start()
        except Exception:
            pass

    _t.Thread(target=_warm, daemon=True).start()


def build_adapters() -> dict[str, Adapter]:
    """Real mode loads ONLY real adapters (Shravan's call, Nov 3,
    2026: no demo devices on his real dashboard -- mock light cards
    for rooms he doesn't have were exactly the clutter he killed).
    Mock stays the default everywhere else (dev/tests). A real brand
    that is not configured/found is skipped with a clear log line
    instead of crashing the whole app."""
    adapters: dict[str, Adapter] = {}
    if settings.adapter_mode != "real":
        adapters["mock"] = MockAdapter()
        return adapters

    if settings.hue_bridge_ip and settings.hue_api_key:
        from .adapters.hue import HueAdapter
        adapters["hue"] = HueAdapter(settings.hue_bridge_ip, settings.hue_api_key)
        print("[home-control] Hue adapter enabled")
    try:
        from .adapters.sonos import SonosAdapter
        adapters["sonos"] = SonosAdapter()
        print("[home-control] Sonos adapter enabled (discovery happens per-request)")
    except Exception as e:  # soco not installed / not on home network
        print(f"[home-control] Sonos adapter skipped: {e}")
    try:
        from .adapters.kasa import KasaAdapter
        adapters["kasa"] = KasaAdapter(settings.kasa_device_ips)
        print("[home-control] Kasa adapter enabled")
    except Exception as e:
        print(f"[home-control] Kasa adapter skipped: {e}")
    try:
        from pathlib import Path as _Path

        tuya_cfg = _Path.home() / ".brina" / "tuya_devices.json"
        if tuya_cfg.exists():
            from .adapters.tuya import TuyaAdapter
            adapters["tuya"] = TuyaAdapter(str(tuya_cfg))
            print("[home-control] Tuya adapter enabled (Feit bulbs, local)")
    except Exception as e:
        print(f"[home-control] Tuya adapter skipped: {e}")
    return adapters


ADAPTERS = build_adapters()


def adapter_for(device_id: str) -> Adapter:
    prefix = device_id.split(":", 1)[0]
    if prefix not in ADAPTERS:
        raise HTTPException(404, f"No adapter enabled for device '{device_id}'")
    return ADAPTERS[prefix]


async def all_devices() -> list[Device]:
    devices: list[Device] = []
    for adapter in ADAPTERS.values():
        try:
            devices.extend(await adapter.list_devices())
        except Exception as e:
            # One dead brand should not take down every other device.
            print(f"[home-control] {adapter.name} list failed: {e}")
    return devices


# ---------- API ----------

@app.get("/api/health")
async def health():
    return {"ok": True, "mode": settings.adapter_mode, "adapters": list(ADAPTERS),
            "roku_configured": bool(settings.roku_ip)}


# ---------- Roku (Session 5: the monitor's second input) ----------

@app.get("/api/roku/status")
async def roku_status():
    import asyncio as _a

    from . import roku as _roku
    if not _roku.configured():
        return {"configured": False, "on": False}
    try:
        info = await _a.to_thread(_roku.device_info)
    except _roku.RokuError as e:
        return {"configured": True, "reachable": False, "on": False,
                "detail": str(e)}
    return {"configured": True, "reachable": True,
            "on": info.get("power_mode") == "PowerOn", **info}


@app.post("/api/roku/power")
async def roku_power(payload: dict):
    import asyncio as _a

    from . import roku as _roku
    state = str(payload.get("state", "")).lower()
    if state not in ("on", "off"):
        raise HTTPException(400, "state must be 'on' or 'off'")
    try:
        await _a.to_thread(_roku.power_on if state == "on" else _roku.power_off)
    except _roku.RokuError as e:
        raise HTTPException(502, str(e))
    return {"ok": True, "state": state}


@app.post("/api/roku/keypress")
async def roku_keypress(payload: dict):
    import asyncio as _a

    from . import roku as _roku
    key = str(payload.get("key", ""))
    try:
        await _a.to_thread(_roku.keypress, key)
    except _roku.RokuError as e:
        raise HTTPException(502, str(e))
    return {"ok": True, "key": key}


@app.get("/api/devices", response_model=list[Device])
async def list_devices():
    return await all_devices()


@app.get("/api/devices/{device_id}", response_model=Device)
async def get_device(device_id: str):
    for d in await all_devices():
        if d.id == device_id:
            return d
    raise HTTPException(404, "Device not found")


@app.put("/api/lights/{device_id}/state", response_model=Device)
async def set_light(device_id: str, update: LightUpdate):
    try:
        return await adapter_for(device_id).set_light(device_id, update)
    except KeyError:
        raise HTTPException(404, "Light not found on that adapter")


@app.post("/api/lights/{device_id}/toggle", response_model=Device)
async def toggle_light(device_id: str):
    current = await get_device(device_id)
    if current.light is None:
        raise HTTPException(400, "Not a light")
    return await adapter_for(device_id).set_light(
        device_id, LightUpdate(on=not current.light.on))


@app.post("/api/speakers/{device_id}/play", response_model=Device)
async def play(device_id: str):
    try:
        return await adapter_for(device_id).play(device_id)
    except KeyError:
        raise HTTPException(404, "Speaker not found")


@app.post("/api/speakers/{device_id}/pause", response_model=Device)
async def pause(device_id: str):
    try:
        return await adapter_for(device_id).pause(device_id)
    except KeyError:
        raise HTTPException(404, "Speaker not found")


@app.put("/api/speakers/{device_id}/volume", response_model=Device)
async def set_volume(device_id: str, update: VolumeUpdate):
    try:
        return await adapter_for(device_id).set_volume(device_id, update.volume)
    except KeyError:
        raise HTTPException(404, "Speaker not found")



def _wake_music_if_morning() -> None:
    """His ask (Nov 4, 2026): light music to wake up too.
    After the morning greeting or brief, when it is morning
    (05:00-10:30 local) and the speaker sits idle, start the
    Relax playlist low (15). Never hijacks playing music --
    the greeting pipeline hands his music back first, and a
    PLAYING state here means hands off."""
    import os as _os
    from datetime import datetime as _dt

    now = _dt.now()
    if not (5 <= now.hour + now.minute / 60 <= 10.5):
        return
    raw = _os.environ.get("BRINA_RELAX_PLAYLIST", "")
    if not raw:
        return
    try:
        adapter = ADAPTERS.get("sonos")
        speakers = adapter._speakers() if adapter is not None else {}
        sp = next(iter(speakers.values()), None)
        if sp is None:
            return
        state = sp.get_current_transport_info()["current_transport_state"]
        if state == "PLAYING":
            return
        ok, msg = _play_music(_spotify_uri(raw),
                              favorites=("BRINA Relax",))
        print(f"[brina] wake music: {msg}")
        if ok:
            try:
                sp.play_mode = "SHUFFLE_NOREPEAT"
                sp.volume = 20
            except Exception:
                pass
    except Exception as e:
        print(f"[brina] wake music skipped: {e}")

_UNDERLAY = {"date": None}


def _morning_underlay_start() -> bool:
    """Light music under the morning intro (his ask, Dec 2,
    2026): the Relax playlist starts SOFT (10) before she
    speaks; the announcement pipeline ducks it under her
    voice and hands it back; the assembly raises it when
    the brief ends. Idle speakers only -- never stomps
    sleep rain or music he started himself."""
    import os as _os

    raw = _os.environ.get("BRINA_RELAX_PLAYLIST", "")
    if not raw:
        return False
    try:
        adapter = ADAPTERS.get("sonos")
        speakers = adapter._speakers() if adapter is not None else {}
        sp = next(iter(speakers.values()), None)
        if sp is None:
            return False
        state = sp.get_current_transport_info()[
            "current_transport_state"]
        if state == "PLAYING":
            return False
        ok, msg = _play_music(_spotify_uri(raw),
                              favorites=("BRINA Relax",))
        print(f"[brina] underlay: {msg}")
        if ok:
            import datetime as _dt

            _UNDERLAY["date"] = _dt.date.today().isoformat()
            try:
                sp.play_mode = "SHUFFLE_NOREPEAT"
                sp.volume = 15
            except Exception:
                pass
            return True
    except Exception as e:
        print(f"[brina] underlay skipped: {e}")
    return False


def _morning_underlay_raise() -> None:
    """The brief is done: bring the underlay up to morning
    level (18). Only if the underlay actually started
    today -- his own music keeps its own volume."""
    import datetime as _dt

    if _UNDERLAY.get("date") != _dt.date.today().isoformat():
        return
    try:
        adapter = ADAPTERS.get("sonos")
        speakers = adapter._speakers() if adapter is not None else {}
        sp = next(iter(speakers.values()), None)
        if sp is not None:
            sp.volume = 23
    except Exception:
        pass


@app.post("/api/morning/underlay")
async def morning_underlay():
    import asyncio as _a

    started = await _a.to_thread(_morning_underlay_start)
    return {"ok": started}


@app.post("/api/morning/underlay/raise")
async def morning_underlay_raise():
    import asyncio as _a

    await _a.to_thread(_morning_underlay_raise)
    return {"ok": True}


@app.post("/api/system/activate")
async def system_activate():
    """The app's Power button: chime + greeting on the speaker."""
    for d in await all_devices():
        if d.type.value == "speaker":
            adapter = adapter_for(d.id)
            if hasattr(adapter, "activate_system"):
                await adapter.activate_system(d.id)
            _wake_music_if_morning()
            return {"ok": True, "speaker": d.name}
    raise HTTPException(404, "No speaker found")


@app.get("/api/scenes")
async def list_scenes():
    return [{"name": k, "label": v["label"]} for k, v in SCENES.items()]


@app.post("/api/scenes/{scene_name}/activate")
async def activate_scene(scene_name: str):
    if scene_name not in SCENES:
        raise HTTPException(404, "Unknown scene")
    scene = SCENES[scene_name]
    devices = await all_devices()
    changed = []
    for rule in scene.get("lights", []):
        for d in devices:
            if d.type.value != "light":
                continue
            haystack = f"{d.name} {d.room}".lower()
            if rule["match"].lower() in haystack:
                payload = {k: v for k, v in rule.items() if k != "match"}
                changed.append(await adapter_for(d.id).set_light(d.id, LightUpdate(**payload)))
    for rule in scene.get("speakers", []):
        for d in devices:
            if d.type.value != "speaker":
                continue
            if rule["match"].lower() in f"{d.name} {d.room}".lower():
                if rule.get("pause"):
                    changed.append(await adapter_for(d.id).pause(d.id))
                if rule.get("volume") is not None:
                    changed.append(await adapter_for(d.id).set_volume(d.id, rule["volume"]))
    return {"scene": scene_name, "changed": len(changed)}


# Live choreography state: the mode thread narrates what it is
# doing (speaking -> music/rain -> ready) and the dashboard
# polls this to keep the UI in step with the sound -- a tap
# used to change the screen instantly while the room took ~3s
# to catch up, which read as broken (Nov 4, 2026).
_room_status = {"mode": None, "stage": "idle", "detail": ""}


def _set_status(mode, stage, detail=""):
    _room_status.update(mode=mode, stage=stage, detail=detail)


@app.get("/api/room-modes/status")
async def room_mode_status():
    return dict(_room_status)


@app.get("/api/room-modes")
async def list_room_modes():
    return [{"name": k, "label": v["label"]}
            for k, v in ROOM_MODES.items() if "label" in v]


@app.post("/api/room-modes/{mode_name}/activate")
async def activate_room_mode(mode_name: str):
    """Tap -> plan back INSTANTLY; the room work runs in a
    background thread (his standing complaint, Nov 3, 2026: the
    tap waited on speaker round-trips and felt broken-slow).
    Order inside the thread is the product: set the stage,
    she speaks, THEN the content starts -- line first, music
    after, every time."""
    if mode_name not in ROOM_MODES:
        raise HTTPException(404, "Unknown room mode")
    plan = build_plan(mode_name)
    import os as _os
    import threading as _threading

    env = plan.get("content_env")
    content_ready = bool(env and _os.environ.get(env))
    executed = ["BRINA is on it"]
    if env and not content_ready:
        executed.append(
            f"content NOT configured: launch the server with {env} set")

    def _run():
        import asyncio as _a

        if plan.get("sonos_program") != "sleep_rain_fade":
            try:
                from .sonos_programs import cancel_rain
                cancel_rain()
            except Exception:
                pass

        async def _stage():
            sonos = plan.get("sonos") or {}
            ip = None
            if sonos:
                for d in await all_devices():
                    if d.type.value != "speaker":
                        continue
                    adapter = adapter_for(d.id)
                    if hasattr(adapter, "_speakers"):
                        for sp in adapter._speakers().values():
                            ip = sp.ip_address
                            break
                    if sonos.get("volume") is not None:
                        await adapter.set_volume(d.id, sonos["volume"])
                    act = sonos.get("action")
                    if act == "play" and not content_ready \
                            and not plan.get("sonos_program"):
                        await adapter.play(d.id)
                    elif act == "pause":
                        await adapter.pause(d.id)
                    break
            if plan.get("mac_notify"):
                from .mac_control import notify
                notify("BRINA", plan["mac_notify"])
            if plan.get("roku"):
                # Session 5 (Nov 5, 2026): the mode's Roku step.
                # Work kills the Roku so the monitor falls back
                # to the laptop; Relax wakes it for the aquarium.
                # apply() never raises -- a dead Roku skips its
                # step, the mode still lands.
                from . import roku as _roku
                _ok, _msg = await _a.to_thread(_roku.apply, plan["roku"])
                print(f"[brina] mode roku: {_msg}")
            return ip

        speaker_ip = None
        try:
            speaker_ip = _a.run(_stage())
        except Exception as e:
            print(f"[brina] mode stage failed: {e}")
        if plan.get("speak"):
            _set_status(mode_name, "speaking", plan["speak"])
            from .announce import speak_on_sonos
            speak_on_sonos(plan["speak"], speaker_ip=speaker_ip)
        if plan.get("sonos_program") == "sleep_rain_fade" and speaker_ip:
            _set_status(mode_name, "rain", "Rain starting")
            try:
                import soco

                from .sonos_programs import execute_sleep_rain
                execute_sleep_rain(soco.SoCo(speaker_ip), start_volume=15)
            except Exception as e:
                print(f"[brina] sleep rain failed: {e}")
        elif content_ready:
            _set_status(mode_name, "music", "Starting the music")
            uri = _spotify_uri(_os.environ.get(env, ""))
            ok, msg = _play_music(uri, favorites=(f"BRINA {mode_name.title()}",))
            print(f"[brina] mode content: {msg}" if ok
                  else f"[brina] mode content FAILED: {msg}")
            if not ok:
                _set_status(mode_name, "error", msg)
                return
        _set_status(mode_name, "ready")

    _threading.Thread(target=_run, daemon=True).start()
    return {**plan, "executed": executed,
            "content_ready": content_ready}


def _now_playing() -> dict | None:
    """Sonos now-playing for the big screen's glass card.
    Best-effort: any failure means the card just doesn't
    render (ambient faces never show errors)."""
    try:
        adapter = ADAPTERS.get("sonos")
        if adapter is None:
            return None
        speakers = adapter._speakers()
        if not speakers:
            return None
        sp = next(iter(speakers.values()))
        info = sp.get_current_track_info() or {}
        state = sp.get_current_transport_info().get(
            "current_transport_state", "")
        art = info.get("album_art_uri") or ""
        if art and not art.startswith("http"):
            try:
                art = sp.get_album_art_full_uri(art)
            except Exception:
                art = ""
        if not info.get("title") and state != "PLAYING":
            return None
        return {
            "title": info.get("title") or "",
            "artist": info.get("artist") or "",
            "album": info.get("album") or "",
            "art_uri": art,
            "playing": state == "PLAYING",
            "volume": sp.volume,
        }
    except Exception:
        return None


@app.get("/api/screen")
async def get_screen(request: Request):
    """The BRINA Screen Roku channel's data feed (Track B).

    Screen 2.4: when something is playing, the feed's art_uri
    is rewritten to this server's art proxy (below) with a
    per-track key, so the channel loads art from the same
    server it already trusts for data -- and reloads it when
    the track changes."""
    import asyncio as _a
    import hashlib as _h

    from .screen_data import build
    np = await _a.to_thread(_now_playing)
    data = build(_room_status, now_playing=np)
    npd = data.get("now_playing") or {}
    if npd.get("art_uri"):
        key = _h.md5((npd.get("title", "")
                      + npd["art_uri"]).encode()).hexdigest()[:10]
        data["now_playing"] = {
            **npd,
            "art_uri": f"{request.base_url}api/screen/art?k={key}",
        }
    return data


_art_cache: dict = {"src": "", "bytes": b"",
                    "ctype": "image/jpeg", "at": 0.0}


@app.get("/api/screen/art")
async def get_screen_art():
    """Album art proxy (Screen 2.4). Fetches the current
    track's art from the speaker server-side and re-serves
    it; 60-second cache per source so the speaker is not
    hammered. Any failure is a plain 404/502 -- the channel
    keeps its placeholder and retries on its own schedule."""
    import asyncio as _a
    import time as _time
    import urllib.request as _u

    np = await _a.to_thread(_now_playing)
    candidates = []
    src0 = (np or {}).get("art_uri") or ""
    if src0:
        candidates.append(src0)

    def _alt_src():
        # Second opinion: the adapter's own absolutizer,
        # straight from the speaker's track info.
        try:
            from .adapters.sonos import _art_uri
            adapter = ADAPTERS.get("sonos")
            if adapter is None:
                return ""
            speakers = adapter._speakers()
            if not speakers:
                return ""
            sp = next(iter(speakers.values()))
            return _art_uri(sp, sp.get_current_track_info() or {}) or ""
        except Exception:
            return ""

    alt = await _a.to_thread(_alt_src)
    if alt and alt not in candidates:
        candidates.append(alt)
    if not candidates:
        raise HTTPException(404, "no art for current track")
    now = _time.time()

    def _fetch(url):
        req = _u.Request(url, headers={"User-Agent": "BRINA/1.0"})
        with _u.urlopen(req, timeout=6) as r:
            return r.read()

    def _magic_ctype(data):
        if data[:3] == b"\xff\xd8\xff":
            return "image/jpeg"
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return "image/png"
        if data[:4] == b"GIF8":
            return "image/gif"
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            return "image/webp"
        return ""

    # The speaker can answer 200 with an XML error page --
    # only real image bytes (magic header) count as art.
    # Cache is keyed per candidate, first magic-valid wins.
    for src in candidates:
        if (_art_cache["src"] == src and _art_cache["bytes"]
                and now - _art_cache["at"] < 60):
            return Response(content=_art_cache["bytes"],
                            media_type=_art_cache["ctype"])
        try:
            data = await _a.to_thread(_fetch, src)
        except Exception:
            continue
        ctype = _magic_ctype(data)
        if not ctype:
            continue
        _art_cache.update({"src": src, "bytes": data,
                           "ctype": ctype, "at": now})
        return Response(content=data, media_type=ctype)
    raise HTTPException(502, "art fetch failed")


_proxy_cache: dict = {"k": "", "bytes": None, "ctype": "", "at": 0.0}


@app.get("/api/screen/proxy")
async def get_screen_proxy(k: str = ""):
    """Story-image proxy (Screen 2.6): serves the image the
    feed registered under key k (tech<i>, knicks0, chelsea0)
    -- the album-art proxy's twin for news photos. 5-minute
    cache per key+target."""
    import asyncio as _a
    import time as _time
    import urllib.request as _u

    from .screen_data import image_target
    src = image_target(k)
    if not src:
        raise HTTPException(404, "no image for key")
    now = _time.time()
    ck = k + "|" + src
    if (_proxy_cache["k"] == ck and _proxy_cache["bytes"]
            and now - _proxy_cache["at"] < 300):
        return Response(content=_proxy_cache["bytes"],
                        media_type=_proxy_cache["ctype"])

    def _fetch():
        req = _u.Request(src, headers={"User-Agent": "BRINA/1.0"})
        with _u.urlopen(req, timeout=6) as r:
            return r.read(), (r.headers.get_content_type()
                              or "image/jpeg")

    try:
        data, ctype = await _a.to_thread(_fetch)
    except Exception:
        raise HTTPException(502, "image fetch failed")
    _proxy_cache.update({"k": ck, "bytes": data,
                         "ctype": ctype, "at": now})
    return Response(content=data, media_type=ctype)


_LAST_BRIEF = {"at": 0.0}


def _speak_brief_now(force: bool = False) -> None:
    """The spoken rundown, fired from code -- same body as
    the /api/brief/speak endpoint (which now calls this).

    Guard (Dec 2, 2026): speeches serialize on the room
    lock, so a re-trigger while one is playing QUEUES a
    full second brief -- which reads as an endless loop.
    Auto re-triggers within 90s are dropped; the manual
    endpoint passes force=True."""
    import threading as _threading
    import time as _time

    if not force and _time.time() - _LAST_BRIEF["at"] < 90:
        print("[brina] brief skipped: one just started")
        return
    _LAST_BRIEF["at"] = _time.time()

    def _go():
        ip = None
        try:
            for a in ADAPTERS.values():
                if hasattr(a, "_speakers"):
                    for sp in a._speakers().values():
                        ip = sp.ip_address
                        break
        except Exception:
            pass
        from .announce import speak_on_sonos
        from .brief import brief_text

        speak_on_sonos(brief_text(), speaker_ip=ip)
        _wake_music_if_morning()

    _threading.Thread(target=_go, daemon=True).start()


def _sonos_resumable(sp) -> bool:
    """Is there a track on the speaker to resume?"""
    try:
        t = sp.get_current_track_info()
        return bool(t and (t.get("title") or t.get("uri")))
    except Exception:
        return False


def _sonos_toggle() -> bool:
    """Play/pause toggle for the Roku remote's Play key
    (Screen 2.0 relay). Returns the new playing state."""
    adapter = ADAPTERS.get("sonos")
    if adapter is None:
        return False
    speakers = adapter._speakers()
    if not speakers:
        return False
    sp = next(iter(speakers.values()))
    state = sp.get_current_transport_info().get(
        "current_transport_state", "")
    if state == "PLAYING":
        sp.pause()
        return False
    if _sonos_resumable(sp):
        sp.play()
        return True
    # Truly idle: Play means the morning rundown (his law).
    # Only the server knows the real speaker state -- the
    # channel's payload guess kept starting the brief OVER
    # playing music (his bug report, Dec 2, 2026).
    _speak_brief_now()
    return True


def _sonos_set(want_play: bool) -> bool:
    """Discrete play/pause for the Roku remote's dedicated
    buttons (Dec 2, 2026): pause must ALWAYS pause -- during
    the spoken brief a toggle could read the ducked state and
    resume music instead of stopping the sound."""
    adapter = ADAPTERS.get("sonos")
    if adapter is None:
        return False
    speakers = adapter._speakers()
    if not speakers:
        return False
    sp = next(iter(speakers.values()))
    if not want_play:
        sp.pause()
        return False
    state = sp.get_current_transport_info().get(
        "current_transport_state", "")
    if state == "PLAYING":
        return True
    if _sonos_resumable(sp):
        sp.play()
    else:
        _speak_brief_now()
    return True


def _sonos_volume(delta: int) -> int:
    """Sonos volume step for the Roku remote's FF/Rew keys
    (Dec 2, 2026 -- wallpaper cycling retired, sound control
    wanted). Clamped 0..60; returns the new volume or -1."""
    adapter = ADAPTERS.get("sonos")
    if adapter is None:
        return -1
    speakers = adapter._speakers()
    if not speakers:
        return -1
    sp = next(iter(speakers.values()))
    v = max(0, min(60, sp.volume + delta))
    sp.volume = v
    return v


def _sonos_skip(direction: str) -> bool:
    """Next/previous track for the Roku remote's Left/Right
    keys (Screen 2.7)."""
    adapter = ADAPTERS.get("sonos")
    if adapter is None:
        return False
    speakers = adapter._speakers()
    if not speakers:
        return False
    sp = next(iter(speakers.values()))
    if direction == "next":
        sp.next()
    else:
        sp.previous()
    return True


@app.post("/api/screen/remote")
async def screen_remote(payload: dict):
    """Relay from the BRINA Screen channel's remote keys.
    v1 vocabulary: playpause (the Sonos). Unknown keys are
    acknowledged and ignored -- the channel ships ahead of
    the server safely."""
    import asyncio as _a

    key = str(payload.get("key", ""))
    if key == "playpause":
        playing = await _a.to_thread(_sonos_toggle)
        return {"ok": True, "playing": playing}
    if key in ("pause", "play"):
        playing = await _a.to_thread(_sonos_set, key == "play")
        return {"ok": True, "playing": playing}
    if key in ("volup", "voldown"):
        vol = await _a.to_thread(_sonos_volume, 4 if key == "volup" else -4)
        return {"ok": True, "volume": vol}
    if key in ("next", "prev"):
        done = await _a.to_thread(_sonos_skip, key)
        return {"ok": done, "key": key}
    return {"ok": True, "ignored": key}


@app.get("/api/brief")
async def get_brief():
    """The dashboard Brief panel: weather, his teams + big games,
    calendar (when the secret feed is configured)."""
    from .brief import brief_data
    return brief_data()


@app.post("/api/brief/speak")
async def speak_brief():
    """Morning-review button: Isabella reads the brief aloud."""
    _speak_brief_now(force=True)
    return {"ok": True}



def _spotify_uri(raw: str) -> str:
    """Accept a Spotify share link or a spotify: URI; return the URI."""
    import re as _re
    raw = raw.strip()
    if raw.startswith("spotify:"):
        return raw
    m = _re.search(r"open\.spotify\.com/(playlist|album|track)/([A-Za-z0-9]+)", raw)
    return f"spotify:{m.group(1)}:{m.group(2)}" if m else raw


def _play_music(uri: str, favorites: tuple = ()) -> tuple[bool, str]:
    """Start a Spotify playlist on the speaker. Sonos-native
    chain first (researched Nov 3, 2026 -- the Spotify Web API
    cannot start playback on Sonos, a restricted device):
    Sonos Favorite -> ShareLink -> Spotify Connect as a legacy
    last resort. Attempts are verified on the speaker itself."""
    native_msg = "no Sonos speaker found"
    try:
        from . import sonos_music
        # _speakers() is an INSTANCE method -- calling it on the
        # class raised TypeError on every mode tap, silently
        # killing the native chain in the server while the live
        # test (which passes a real speaker) kept passing
        # (Nov 4, 2026). Use the registered adapter instance.
        adapter = next((a for a in ADAPTERS.values()
                        if hasattr(a, "_speakers")), None)
        speakers = adapter._speakers() if adapter else {}
        if speakers:
            sp = next(iter(speakers.values()))
            return sonos_music.play_music(sp, uri, favorites)
    except Exception as e:
        native_msg = f"native routes errored: {e}"
    from . import spotify_connect
    if spotify_connect.available():
        ok, msg = spotify_connect.play(uri)
        if ok:
            return True, msg + " (via Connect)"
        return False, f"{native_msg}; Connect: {msg}"
    return False, native_msg


@app.post("/api/room-modes/work/answer")
async def work_answer(payload: dict):
    """The answer to Work mode's spoken question (dashboard chips --
    and, once the Bridge exists, Alexa). yes: light music at 12
    (the $BRINA_WORK_PLAYLIST content if set, else the queue).
    no: quiet -- playback paused."""
    import os as _os
    answer = str(payload.get("answer", "")).lower()
    out = []
    for d in await all_devices():
        if d.type.value != "speaker":
            continue
        adapter = adapter_for(d.id)
        if answer == "yes":
            raw = _os.environ.get("BRINA_WORK_PLAYLIST", "")
            if raw:
                ok, msg = _play_music(_spotify_uri(raw), favorites=("BRINA Work",))
                print(f"[brina] work answer content: {msg}")
                if not ok:
                    await adapter.play(d.id)  # fall back to the queue
                    out.append(f"{d.name}: playlist unavailable ({msg}); queue instead")
            else:
                await adapter.play(d.id)
            await adapter.set_volume(d.id, 15)
            out.append(f"{d.name}: light music at 15")
        else:
            await adapter.pause(d.id)
            out.append(f"{d.name}: quiet")
    return {"answer": answer, "executed": out}


# ---------- Web UI ----------

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/")
    async def index():
        return FileResponse(STATIC_DIR / "index.html")


# --- morning auto-assembly (Dec 1, 2026, his call: no tapping) ---
# When the ROKU channel's Morning face asks for its first feed
# of the morning, he's up: he pressed Home and opened BRINA.
# That poll IS the trigger -- the spoken assembly fires itself,
# once a day, no phone, no button. The scheduled watcher stays
# as the fully hands-free option on top.
_AUTO_ASSEMBLY = {"date": None}
_ASSEMBLY_STATE = None  # Path, resolved lazily (tests repoint it)


def _assembly_state_path():
    global _ASSEMBLY_STATE
    if _ASSEMBLY_STATE is None:
        from pathlib import Path as _Path

        _ASSEMBLY_STATE = (_Path(__file__).resolve().parent.parent
                           / "assembly_state.json")
    return _ASSEMBLY_STATE


def _assembly_fired_today() -> bool:
    """Once-a-day, and it survives restarts: the gate used
    to live only in memory, so every server kickstart
    re-armed it and the whole show replayed on his next
    entry -- the 'loop' he kept reporting (Dec 2, 2026)."""
    import datetime as _dt
    import json as _json

    today = _dt.date.today().isoformat()
    if _AUTO_ASSEMBLY["date"] == today:
        return True
    try:
        data = _json.loads(_assembly_state_path().read_text())
        if data.get("date") == today:
            _AUTO_ASSEMBLY["date"] = today
            return True
    except Exception:
        pass
    return False


def _mark_assembly_fired() -> None:
    import datetime as _dt
    import json as _json

    today = _dt.date.today().isoformat()
    _AUTO_ASSEMBLY["date"] = today
    try:
        _assembly_state_path().write_text(
            _json.dumps({"date": today}))
    except Exception:
        pass


def _fire_assembly_thread(wake_screen: bool) -> None:
    import threading as _t
    import time as _time

    from . import roku as _roku
    from .assembly import fire_assembly
    from .morning import wake_config

    def _post(path: str) -> None:
        import urllib.request as _u

        req = _u.Request("http://127.0.0.1:8000" + path, method="POST")
        with _u.urlopen(req, timeout=10) as resp:
            resp.read()

    def _go():
        fire_assembly(wake_config(), _roku, _post, _time.sleep,
                      wake_screen=wake_screen)

    _t.Thread(target=_go, daemon=True).start()


def _maybe_auto_assemble(src: str, payload: dict, fire=None) -> bool:
    if src != "roku":
        return False
    daypart = payload.get("daypart")
    due = daypart in ("morning", "day") or (
        daypart is None and bool(payload.get("is_morning")))
    if not due:
        return False
    from .morning import wake_config

    if not wake_config().get("auto_assembly", True):
        return False
    if _assembly_fired_today():
        return False
    _mark_assembly_fired()
    (fire or (lambda: _fire_assembly_thread(wake_screen=False)))()
    return True


_MORNING_PAYLOAD_CACHE = {"at": 0.0, "payload": None}


@app.get("/api/morning")
async def get_morning(src: str = ""):
    """Morning Mode feed (Dec 1, 2026): the detailed morning
    payload -- weather, meetings, workout list, watchlist,
    sports, tech -- for the Roku morning scene and the phone
    morning page. Assembled in app/morning.py from the same
    trusted sources as the brief and the screen feed."""
    import asyncio as _a
    import time as _t

    from .morning import build_morning
    np = await _a.to_thread(_now_playing)
    cached = _MORNING_PAYLOAD_CACHE["payload"]
    if cached is not None and _t.time() - _MORNING_PAYLOAD_CACHE["at"] < 120:
        # A full build can outlast the Roku channel's fetch
        # patience when any one section's source hangs --
        # the channel then never gets data and the splash
        # never lifts, even though the server answers 200
        # (his live bug, Dec 2, 2026). Serve the cached
        # build; now_playing is refreshed on every poll.
        payload = {**cached, "now_playing": np}
    else:
        payload = await _a.to_thread(build_morning, _room_status, np)
        _MORNING_PAYLOAD_CACHE.update(
            {"at": _t.time(), "payload": payload})
    _maybe_auto_assemble(src, payload)
    return payload


@app.post("/api/morning/start")
async def morning_start():
    """Manual override (phone button / debugging): fire the
    full assembly NOW, screen wake included."""
    _fire_assembly_thread(wake_screen=True)
    return {"ok": True, "started": True}


@app.get("/api/morning/wake")
async def morning_wake_get():
    from .morning import wake_config
    return wake_config()


@app.post("/api/morning/wake")
async def morning_wake_set(payload: dict):
    from .morning import save_wake_config
    return save_wake_config(payload or {})


@app.post("/api/workout/complete")
async def workout_complete(payload: dict):
    from .workout import complete
    name = (payload or {}).get("name", "")
    done = (payload or {}).get("done", True)
    if not name:
        raise HTTPException(400, "name required")
    names = complete(name, bool(done))
    _MORNING_PAYLOAD_CACHE["at"] = 0.0
    return {"ok": True, "completed": sorted(names)}


@app.post("/api/workout/camera")
async def workout_camera(payload: dict):
    from .workout import log_camera
    exercise = (payload or {}).get("exercise", "")
    reps = int((payload or {}).get("reps", 0))
    if not exercise or reps <= 0:
        raise HTTPException(400, "exercise and reps required")
    log_camera(exercise, reps)
    return {"ok": True}


@app.get("/api/workout/today")
async def workout_today():
    from .morning import _workouts
    from .workout import camera_today, completed_today, summary_text
    ws = _workouts()
    return {"completed": sorted(completed_today()),
            "camera": camera_today(),
            "summary": summary_text(ws)}


@app.post("/api/workout/summary")
async def workout_summary():
    """The mandatory end-of-session summary (his Fitness
    Coach law): BRINA speaks it on the Sonos."""
    import threading as _t

    from .morning import _workouts
    from .workout import summary_text
    text = summary_text(_workouts())

    def _go():
        ip = None
        try:
            for a in ADAPTERS.values():
                if hasattr(a, "_speakers"):
                    for sp in a._speakers().values():
                        ip = sp.ip_address
                        break
        except Exception:
            pass
        from .announce import speak_on_sonos
        speak_on_sonos(text, speaker_ip=ip)

    _t.Thread(target=_go, daemon=True).start()
    return {"ok": True, "text": text}


@app.get("/morning")
async def morning_page():
    return FileResponse(STATIC_DIR / "morning.html")


@app.get("/phone")
async def phone_page():
    return FileResponse(STATIC_DIR / "phone.html")


@app.get("/workout")
async def workout_page():
    return FileResponse(STATIC_DIR / "workout.html")


def _speak_freeform(text: str) -> None:
    """Speak arbitrary text on the Sonos (Ask answers). Runs
    in a thread; finds the speaker the same way the brief
    speaker does."""
    import threading as _t

    def _go():
        ip = None
        try:
            for a in ADAPTERS.values():
                if hasattr(a, "_speakers"):
                    for sp in a._speakers().values():
                        ip = sp.ip_address
                        break
        except Exception:
            pass
        from .announce import speak_on_sonos
        speak_on_sonos(text, speaker_ip=ip)

    _t.Thread(target=_go, daemon=True).start()


@app.get("/api/ask/status")
async def ask_status():
    from . import llm
    return {"enabled": llm.enabled(), "healthy": llm.healthy()}


@app.post("/api/ask")
async def ask(payload: dict):
    """Ask BRINA (OLLAMA-PLAN.md): free-form text -> fast-path
    phrasebook -> llama3.1:8b behind the validation gate ->
    existing code executes. The model never touches a device;
    an off-spec answer becomes a clarify, never a guess."""
    import asyncio as _a
    import os as _os
    import threading as _t

    from .intents import route
    text = ((payload or {}).get("text") or "").strip()
    if not text:
        raise HTTPException(400, "text required")
    action = await _a.to_thread(route, text)
    kind = action.get("action")

    if kind == "activate_mode":
        mode = action["mode"]
        await activate_room_mode(mode)
        return {**action, "reply": f"{mode.title()} mode — she's on it."}
    if kind == "play_music":
        name = action["playlist"]
        env = {"relax": "BRINA_RELAX_PLAYLIST",
               "work": "BRINA_WORK_PLAYLIST",
               "workout": "BRINA_WORKOUT_PLAYLIST"}[name]
        raw = _os.environ.get(env, "")
        if not raw:
            return {**action, "reply": f"The {name} playlist isn't "
                                        "configured on the server."}
        _t.Thread(target=_play_music,
                  args=(_spotify_uri(raw),),
                  kwargs={"favorites": (f"BRINA {name.title()}",)},
                  daemon=True).start()
        return {**action, "reply": f"Playing your {name} playlist."}
    if kind == "stop":
        for d in await all_devices():
            if d.type.value == "speaker":
                await pause(d.id)
                return {**action, "reply": "Stopped."}
        return {**action, "reply": "No speaker found."}
    if kind == "set_volume":
        target = action.get("volume")
        if target is None and "delta" in action:
            np = await _a.to_thread(_now_playing)
            cur = (np or {}).get("volume") or 25
            target = max(0, min(50, cur + action["delta"]))
        for d in await all_devices():
            if d.type.value == "speaker":
                await set_volume(d.id, VolumeUpdate(volume=target))
                return {**action, "reply": f"Volume {target}."}
        return {**action, "reply": "No speaker found."}
    if kind == "brief":
        await speak_brief()
        return {**action, "reply": "Reading your brief."}
    if kind == "answer":
        _speak_freeform(action["text"])
        return {**action, "reply": action["text"]}
    if action.get("source") == "offline":
        return {**action, "reply": "My brain's offline right now — "
                                   "direct commands still work: a mode, "
                                   "music, volume, or 'brief'."}
    return {**action, "reply": "I didn't quite get that — try a mode, "
                               "music, volume, or ask about your day."}


@app.get("/api/scores")
async def get_scores():
    """Today's tracked games WITH scores/status -- the
    Ambient Console hero card eats this (Nov 4, 2026)."""
    from .fixtures import todays_scores
    return todays_scores()


@app.get("/api/markets")
async def get_markets():
    from .brief_extras import etf_quotes
    return etf_quotes()


@app.get("/api/tech")
async def get_tech():
    from .brief_extras import tech_headlines_rich
    return tech_headlines_rich()


@app.get("/console")
async def console_page():
    return FileResponse(STATIC_DIR / "console.html")


@app.get("/api/news")
async def team_news():
    """Knicks + Chelsea headlines for the dashboard (app/news.py)."""
    from . import news as _news
    return _news.get_news()
