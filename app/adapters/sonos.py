"""Sonos via SoCo -- pure local network control (UPnP under the hood).
No Sonos account, no cloud. Install with requirements-real.txt.

Discovery note: SoCo finds speakers by multicast. It works on a normal
home Wi-Fi network from the machine running this server. It will NOT
find your speaker if the server runs in a cloud VM -- it has to run at
home, on the same network as the speaker.
"""
from __future__ import annotations

from ..models import Device, DeviceType, LightUpdate, SpeakerState
from .base import Adapter

# --- Test tone (filler noise) -----------------------------------------
# A soft two-note chime (E5 -> A5, ~1.2s), generated with the stdlib
# only -- no audio asset to ship. Served to the speaker over the LAN
# by a tiny long-lived HTTP server, the same handoff as announcements.
import functools
import http.server
import math
import socket
import struct
import threading
import wave
from pathlib import Path

TONE_PATH = Path("/tmp/brina_activation_v4.wav")
TONE_PORT = 8766
_tone_server_started = False


def _ensure_tone_file() -> Path:
    """The activation sound (v4 = his pick, Nov 3, 2026): "G2 --
    Gong Hum Refined," the winner of a 12-candidate audition.
    A warm low bell (110 Hz inharmonic partials) floating on a
    sustained hum bed (110 + 164.81 Hz) with a 55 Hz sub, one
    and a half seconds, a long fade-out, and a faint glassy
    sweep on the attack for the high-tech sheen -- quiet, so it
    reads as polish, not pitch. Synthesized with the stdlib;
    the audition files live in chimes/.
    """
    if TONE_PATH.exists():
        return TONE_PATH
    rate = 44100
    total = int(rate * 1.5)
    samples = [0.0] * total
    for freq, gain in ((110.0, 0.30), (164.81, 0.20)):
        for i in range(total):
            t = i / rate
            v = sum(math.sin(2 * math.pi * freq * t * h) / h for h in (1, 2, 3))
            samples[i] += gain * v * min(1.0, t / 0.12) * math.exp(-2.6 * t)
    for ratio, gain, decay in ((1.0, 0.5, 2.6), (2.02, 0.26, 3.4), (2.94, 0.14, 4.2)):
        for i in range(total):
            t = i / rate
            samples[i] += (gain * math.sin(2 * math.pi * 110.0 * ratio * t)
                           * math.exp(-decay * t) * min(1.0, t / 0.01))
    for i in range(total):
        t = i / rate
        samples[i] += 0.13 * math.sin(2 * math.pi * 55.0 * t) * math.exp(-1.6 * t)
        samples[i] += 0.04 * math.sin(
            2 * math.pi * (1800 + 700 * min(1.0, t / 0.3)) * t) * math.exp(-6 * t)
    peak = max(abs(v) for v in samples) or 1.0
    scale = 0.85 * 32767 / peak
    frames = b"".join(
        struct.pack("<h", max(-32767, min(32767, int(v * scale))))
        for v in samples
    )
    with wave.open(str(TONE_PATH), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(frames)
    return TONE_PATH
    rate = 44100
    total = int(rate * 1.7)
    samples = [0.0] * total

    def add_note(f0, f1, start, dur, gain=0.5):
        s0 = int(rate * start)
        n = int(rate * dur)
        for i in range(n):
            if s0 + i >= total:
                break
            t = i / rate
            freq = f0 + (f1 - f0) * min(1.0, t / 0.18)  # power-up glide
            phase = 2 * math.pi * freq * t
            v = sum(math.sin(phase * h) / h for h in (1, 2, 3, 4, 5))
            attack = min(1.0, t / 0.06)
            env = attack * math.exp(-2.2 * t / dur)
            samples[s0 + i] += gain * env * v

    add_note(146.83, 164.81, 0.0, 1.1)          # D3 gliding up to E3
    add_note(220.0, 220.0, 0.16, 1.3, 0.42)     # A3 joins, the resolve
    for i in range(total):                       # A1 sub underneath
        t = i / rate
        samples[i] += 0.16 * math.sin(2 * math.pi * 55.0 * t) * math.exp(-1.1 * t)
    frames = b"".join(
        struct.pack("<h", max(-32767, min(32767, int(v * 9000))))
        for v in samples
    )
    with wave.open(str(TONE_PATH), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(frames)
    return TONE_PATH
    rate = 44100
    total = int(rate * 1.6)
    samples = [0.0] * total
    notes = [(440.0, 0.0), (554.37, 0.11), (659.25, 0.22), (880.0, 0.33)]
    for freq, start in notes:
        s0 = int(rate * start)
        dur = int(rate * 0.9)
        for i in range(dur):
            if s0 + i >= total:
                break
            env = math.exp(-3.0 * i / dur)
            samples[s0 + i] += env * (
                math.sin(2 * math.pi * freq * i / rate)
                + 0.35 * math.sin(2 * math.pi * freq * 2 * i / rate)
            ) * 0.5
    for i in range(total):  # quiet A2 pad underneath
        samples[i] += 0.08 * math.sin(2 * math.pi * 110.0 * i / rate) * (i / total)
    frames = b"".join(
        struct.pack("<h", max(-32767, min(32767, int(v * 12000))))
        for v in samples
    )
    with wave.open(str(TONE_PATH), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(frames)
    return TONE_PATH
    rate = 44100
    frames = b""
    for freq, dur in ((659.25, 0.55), (880.0, 0.75)):
        n = int(rate * dur)
        frames += b"".join(
            struct.pack("<h", int(12000 * math.sin(2 * math.pi * freq * i / rate)
                                  * (1 - i / n)))
            for i in range(n)
        )
    with wave.open(str(TONE_PATH), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(frames)
    return TONE_PATH


def _local_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))  # no traffic sent; picks the LAN interface
        return s.getsockname()[0]
    finally:
        s.close()


def test_tone_url() -> str:
    global _tone_server_started
    _ensure_tone_file()
    if not _tone_server_started:
        handler = functools.partial(
            http.server.SimpleHTTPRequestHandler, directory="/tmp")

        class _QuietTone(http.server.HTTPServer):
            def handle_error(self, *args):
                pass

        server = _QuietTone(("0.0.0.0", TONE_PORT), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        _tone_server_started = True
    return f"http://{_local_ip()}:{TONE_PORT}/{TONE_PATH.name}"


def _speak_live(speaker) -> None:
    """Second half of the empty-queue Play: Isabella confirms the
    connection out loud, once the chime finishes."""
    import time as _time

    from ..announce import generate_tts, power_greeting

    out = Path("/tmp/brina_live.wav")
    try:
        generate_tts(power_greeting(), out)
    except Exception:
        return  # the chime already proved the connection
    deadline = _time.time() + 5
    while _time.time() < deadline:
        state = speaker.get_current_transport_info().get(
            "current_transport_state")
        if state != "PLAYING":
            break
        _time.sleep(0.25)
    try:
        # A leftover REPEAT_ALL (Sleep's rain) would loop this
        # one-file greeting forever (Nov 4, 2026 repeats bug).
        speaker.play_mode = "NORMAL"
    except Exception:
        pass
    speaker.play_uri(f"http://{_local_ip()}:{TONE_PORT}/{out.name}")
    # Watchdog (Dec 2, 2026): this path is fire-and-forget --
    # nothing else ever stops the greeting. If a leftover
    # repeat mode loops the file, kill it once it overruns.
    import threading as _threading
    import wave as _wave

    try:
        with _wave.open(str(out)) as w:
            _dur = w.getnframes() / float(w.getframerate())
    except Exception:
        _dur = 4.0

    def _guard():
        _time.sleep(_dur + 2.5)
        try:
            t = speaker.get_current_track_info()
            st = speaker.get_current_transport_info().get(
                "current_transport_state")
            if st == "PLAYING" and "brina_live" in (t.get("uri") or ""):
                speaker.pause()
        except Exception:
            pass

    _threading.Thread(target=_guard, daemon=True).start()


def _art_uri(speaker, track) -> str | None:
    uri = (track or {}).get("album_art_uri") or None
    if not uri:
        return None
    if uri.startswith("http"):
        return uri
    try:
        return f"http://{speaker.ip_address}:1400{uri}"
    except Exception:
        return None


class SonosAdapter(Adapter):
    name = "sonos"

    def __init__(self) -> None:
        try:
            import soco  # noqa: F401
        except ImportError as e:
            raise RuntimeError("Install soco first: pip install -r requirements-real.txt") from e

    _cache: dict = {}
    _cache_at: float = 0.0

    def _speakers(self):
        # SoCo discovery is a multicast shout that takes seconds;
        # doing it on EVERY call made dashboard taps feel laggy
        # (his report, Nov 3, 2026). Cache the speaker map for
        # two minutes -- speakers don't move.
        import time as _time
        if SonosAdapter._cache and _time.time() - SonosAdapter._cache_at < 1800:
            return SonosAdapter._cache
        import soco
        SonosAdapter._cache = {
            f"sonos:{s.uid}": s for s in (soco.discover(timeout=3) or [])}
        SonosAdapter._cache_at = _time.time()
        return SonosAdapter._cache

    @staticmethod
    def _to_device(device_id: str, speaker) -> Device:
        info = speaker.get_current_transport_info()
        track = speaker.get_current_track_info()
        return Device(
            id=device_id,
            name=speaker.player_name,
            room=speaker.player_name,
            type=DeviceType.SPEAKER, adapter="sonos",
            speaker=SpeakerState(
                playing=info.get("current_transport_state") == "PLAYING",
                volume=int(speaker.volume),
                current_track=(track.get("title") or None),
                artist=(track.get("artist") or None),
                album=(track.get("album") or None),
                art_uri=_art_uri(speaker, track),
            ),
        )

    async def list_devices(self) -> list[Device]:
        return [self._to_device(k, v) for k, v in self._speakers().items()]

    def _get(self, device_id: str):
        speakers = self._speakers()
        if device_id not in speakers:
            raise KeyError(device_id)
        return speakers[device_id]

    async def set_light(self, device_id: str, update: LightUpdate) -> Device:
        raise NotImplementedError("Sonos is a speaker, not a light")

    async def play(self, device_id: str) -> Device:
        speaker = self._get(device_id)
        track = speaker.get_current_track_info() or {}
        track_uri = track.get("uri") or ""
        # A leftover announcement URL is NOT content: it points at a
        # temporary server on this Mac (ports 8765/8766) that is
        # already gone, so play() would fetch a dead address and
        # produce silence (diagnosed live, Nov 3, 2026: queue 0 but
        # a stale track URI was loaded).
        stale = ":8765/" in track_uri or ":8766/" in track_uri
        has_content = len(speaker.get_queue()) > 0 or (bool(track_uri) and not stale)
        if has_content:
            state = speaker.get_current_transport_info().get(
                "current_transport_state")
            if state != "PLAYING":
                speaker.play()
        # Empty speaker: Play is just Play now (his call, Nov 3,
        # 2026) -- a no-op, never a ritual. The chime + greeting
        # moved to the app's Power-on flow: activate_system().
        return self._to_device(device_id, speaker)

    async def activate_system(self, device_id: str) -> Device:
        """The Power-on moment of the redesigned app: G2 chime,
        then Isabella's greeting. If music is already playing the
        system is plainly on -- don't hijack it."""
        speaker = self._get(device_id)
        state = speaker.get_current_transport_info().get(
            "current_transport_state")
        if state == "PLAYING":
            # Already on and playing: still ACKNOWLEDGE the power
            # tap -- greet through the announcement pipeline
            # (music ducks for ~4s and resumes). The old behaviour
            # (silently do nothing) read as "Power is broken"
            # when he powered on over his own music (Nov 4, 2026).
            def _greet_over_music():
                from ..announce import power_greeting, speak_on_sonos
                speak_on_sonos(
                    power_greeting(),
                    volume=35, speaker_ip=speaker.ip_address)
            threading.Thread(target=_greet_over_music, daemon=True).start()
        if state != "PLAYING":
            # Power-on speaks at speaking volume (30) -- the chime
            # and greeting were whispering at whatever volume the
            # speaker happened to sit at (his note, Nov 3, 2026).
            try:
                speaker.volume = 30
            except Exception:
                pass
            speaker.play_uri(test_tone_url())
            threading.Thread(
                target=_speak_live, args=(speaker,), daemon=True
            ).start()
        return self._to_device(device_id, speaker)

    async def pause(self, device_id: str) -> Device:
        speaker = self._get(device_id)
        # UPnP 701 guard (diagnosed live, Nov 3, 2026): Pause is an
        # invalid transition from STOPPED -- after the activation
        # chime+speech end, the speaker is STOPPED, so a Pause tap
        # crashed the endpoint. Pausing a stopped speaker is a
        # no-op now, not an error. Only pause what's playing.
        state = speaker.get_current_transport_info().get(
            "current_transport_state")
        if state in ("PLAYING", "TRANSITIONING"):
            speaker.pause()
        return self._to_device(device_id, speaker)

    async def play_content_uri(self, device_id: str, uri: str) -> Device:
        """Play a service content URI (Spotify playlist/album) by
        handing it to the speaker's own linked service -- the same
        route Home Assistant uses. Requires the service to be
        linked in the Sonos app; if it isn't, the speaker errors
        and the caller reports that honestly."""
        speaker = self._get(device_id)
        speaker.clear_queue()
        speaker.add_uri_to_queue(uri)
        speaker.play_from_queue(0)
        return self._to_device(device_id, speaker)

    async def set_volume(self, device_id: str, volume: int) -> Device:
        speaker = self._get(device_id)
        speaker.volume = volume
        return self._to_device(device_id, speaker)
