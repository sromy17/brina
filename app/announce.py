"""Level-up feature: ANNOUNCEMENTS on the Sonos.

This is the difference between *operating* a speaker (play/pause) and
*programming* it. An announcement does four things in sequence:

  1. SNAPSHOT  -- save exactly what the speaker is doing right now
                  (track position, queue, volume, play state).
  2. GENERATE  -- turn text into an audio file. On a Mac that is the
                  built-in `say` command; free, offline, no account.
  3. PLAY      -- serve that file from this machine over HTTP and tell
                  the Sonos to play that URL (play_uri). The speaker
                  streams it like any other track.
  4. RESTORE   -- put the snapshot back. Music resumes where it left,
                  volume back to normal. The announcement behaved
                  like an interruption, not a takeover.

Uses once this works: a workout coach that counts sets over your
music, a Pomodoro voice, "call in 5 minutes", a spoken morning
summary, the Sleep mode saying its own checklist. All of those are
just different text fed to this same pipeline.
"""
from __future__ import annotations

import platform
import re
import subprocess
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Snapshot:
    volume: int = 30
    was_playing: bool = False
    track_uri: str | None = None
    track_position: str | None = None  # "0:03:12" format SoCo returns
    queue: list = field(default_factory=list)
    play_mode: str = "NORMAL"


def snapshot_speaker(speaker) -> Snapshot:
    """Read the speaker's current state. `speaker` is a SoCo object in
    real life; tests pass a fake with the same methods."""
    info = speaker.get_current_transport_info()
    track = speaker.get_current_track_info()
    was_playing = info.get("current_transport_state") == "PLAYING"
    try:
        queue = speaker.get_queue() if was_playing else []
    except Exception:
        queue = []
    try:
        play_mode = speaker.play_mode or "NORMAL"
    except Exception:
        play_mode = "NORMAL"
    return Snapshot(
        volume=int(speaker.volume),
        was_playing=was_playing,
        track_uri=track.get("uri") or None,
        track_position=track.get("position") or None,
        queue=list(queue) if queue else [],
        play_mode=play_mode,
    )


def restore_speaker(speaker, snap: Snapshot) -> None:
    """Put a snapshot back. Order matters: queue first, then the track,
    then position, then volume, then play state."""
    if not snap.was_playing:
        # The speaker was stopped: restoring means "still stopped,
        # volume back" -- nothing else. Re-loading its old track here
        # (the original behaviour) could restart content nobody asked
        # for; Session 3's first live run showed this path is also
        # where the invalid pause transition came from.
        speaker.volume = snap.volume
        try:
            state = speaker.get_current_transport_info().get(
                "current_transport_state"
            )
        except Exception:
            state = None
        if state in ("PLAYING", "TRANSITIONING"):
            speaker.pause()
        return
    try:
        speaker.clear_queue()
        for item in snap.queue:
            speaker.add_to_queue(item)
    except Exception:
        pass  # some sources (radio streams) have no queue to restore
    if snap.track_uri:
        try:
            speaker.play_uri(snap.track_uri)
            if snap.track_position:
                speaker.seek(snap.track_position)
        except Exception:
            pass
    speaker.volume = snap.volume
    try:
        # Hand the play mode back too -- an announcement forces
        # NORMAL so its line can't loop, but the music's shuffle
        # (set when the playlist started) should survive being
        # interrupted (Nov 4, 2026).
        speaker.play_mode = snap.play_mode
    except Exception:
        pass
    if snap.was_playing:
        speaker.play()
    else:
        # Live bug found in Session 3 (Nov 3, 2026): pausing a speaker
        # that is already STOPPED is an invalid transition -- Sonos
        # rejects it with UPnP Error 701 "Transition not available".
        # Only pause when there is something playing to pause.
        try:
            state = speaker.get_current_transport_info().get(
                "current_transport_state"
            )
        except Exception:
            state = None
        if state in ("PLAYING", "TRANSITIONING"):
            speaker.pause()


def assert_not_silent(wav_path: str | Path) -> int:
    """Return the loudest sample in a 16-bit WAV. Raises if it is 0.

    Session 3 root cause (Nov 3, 2026): on Shravan's Mac, `say` with
    the DEFAULT voice writes a well-formed WAV of pure silence
    (44.1 kHz, loudest sample 0) -- no error, just empty audio, which
    the Sonos then faithfully played as silence. A named built-in
    voice (Albert) rendered real audio (loudest sample 17611).
    Never trust a generated file again: measure it before serving.
    """
    import struct
    import wave

    with wave.open(str(wav_path)) as w:
        data = w.readframes(w.getnframes())
    samples = struct.unpack("<%dh" % (len(data) // 2), data)
    loudest = max((abs(x) for x in samples), default=0)
    if loudest == 0:
        raise RuntimeError(
            "Generated speech file is pure silence -- the chosen `say` "
            "voice rendered nothing. Pick another voice "
            "(ANNOUNCE_VOICE env var, e.g. Albert or Samantha)."
        )
    return loudest


# How BRINA says the names in this house. Speech text only — the
# written/display text everywhere else stays spelled correctly.
# Shravan = "shrah-VAHN", spelled for speech as two words
# "Shra Vahn" -- winner of his 7-spelling audition (Nov 3, 2026);
# it beat Shruhvahn (rendered shri/shrue-vahn) and Shrahvahn
# (the double "ah" stretched into shraaahvahn). BRINA in all
# caps risks being spelled out letter by letter, so speech gets
# "Brina" (BREE-nuh).
PRONUNCIATIONS = {
    "Shravan": "Shra Vahn",
    "BRINA": "Brina",
    "Brina": "Brina",
}

# Team names the voice mangles (his ear, Nov 3, 2026). Speech
# only; display text keeps the real spellings. Accents are
# stripped before these apply, so keys are accent-free.
TEAM_SPEECH = {
    "Tottenham Hotspur": "Tottnum Hotspur",
    "Atletico Madrid": "Athletico Madrid",
    "Real Madrid": "Reyal Madrid",
    "Bayern Munich": "Byern Munich",
    "Internazionale": "Inter Milan",
    "Paris Saint-Germain": "P S G",
    "El Clasico": "El Classico",
}

_ONES = ["zero", "one", "two", "three", "four", "five", "six",
         "seven", "eight", "nine", "ten", "eleven", "twelve",
         "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
         "eighteen", "nineteen"]
_TENS = {20: "twenty", 30: "thirty", 40: "forty", 50: "fifty"}


def _words(n: int) -> str:
    if n < 20:
        return _ONES[n]
    return _TENS[n - n % 10] + (f" {_ONES[n % 10]}" if n % 10 else "")


_TIME_RE = re.compile(r"\b(\d{1,2}):(\d{2})\s*([AaPp])[Mm]\b")


def _spoken_time(m) -> str:
    """'3:00 PM' read digit-by-digit ('3 0 0 pm') is what he heard
    Nov 3, 2026. Humans say 'three in the afternoon' -- so the
    speech layer rewrites every clock time that way."""
    hour, minute, ap = int(m.group(1)), int(m.group(2)), m.group(3).upper()
    if minute == 0 and hour == 12:
        return "noon" if ap == "P" else "midnight"
    base = _words(hour)
    if minute:
        base += " " + (f"oh {_words(minute)}" if minute < 10
                       else _words(minute))
    if ap == "A":
        part = "in the morning"
    elif hour == 12 or hour <= 4:
        part = "in the afternoon"
    elif hour <= 8:
        part = "in the evening"
    else:
        part = "tonight"
    return f"{base} {part}"


def fix_pronunciation(text: str) -> str:
    # Accents first (Atletico, Classico) -- they trip the G2P.
    text = unicodedata.normalize("NFKD", text).encode(
        "ascii", "ignore").decode()
    for written, spoken in TEAM_SPEECH.items():
        text = text.replace(written, spoken)
    for written, spoken in PRONUNCIATIONS.items():
        text = text.replace(written, spoken)
    text = _TIME_RE.sub(_spoken_time, text)
    text = re.sub(r"(\d)%", r"\1 percent", text)
    # A semicolon list reads as one rushed breath; a full stop
    # is a real pause (his 'it just ran thru the forecast').
    text = text.replace(";", ".")
    return re.sub(r"\s+", " ", text).strip()


def generate_tts_kokoro(
    text: str, out_file: str | Path, voice: str | None = None
) -> Path:
    """Text -> WAV with the local Kokoro neural engine (the Voice
    Engine build, Nov 3, 2026). Free, offline, runs on the Mac.

    kokoro-onnx currently lives in the Homebrew Python 3.10 on
    Shravan's Mac while this app runs in a Python 3.9 venv, so
    generation is delegated to scripts/kokoro_gen.py running under
    python3.10 — a bridge that disappears when the environments are
    consolidated. Voice: $KOKORO_VOICE or af_heart (British female;
    crowned by Shravan Nov 3, 2026 after the auditions). Output is still
    measured by assert_not_silent before it is served.
    """
    import os
    import shutil
    import subprocess
    import sys

    chosen = voice or os.environ.get("KOKORO_VOICE") or "af_heart"
    out = Path(out_file)
    helper = (
        Path(__file__).resolve().parent.parent / "scripts" / "kokoro_gen.py"
    )
    python = shutil.which("python3.10") or sys.executable
    subprocess.run(
        [python, str(helper), fix_pronunciation(text), str(out), chosen],
        check=True,
        timeout=120,
    )
    assert_not_silent(out)
    return out


def generate_tts(text: str, out_file: str | Path) -> Path:
    """Default generation path: Kokoro when its model files are in
    the project (models/), otherwise the macOS `say` fallback."""
    models = Path(__file__).resolve().parent.parent / "models"
    if (models / "kokoro-v1.0.onnx").exists():
        return generate_tts_kokoro(text, out_file)
    return generate_tts_macos(text, out_file)


def generate_tts_macos(
    text: str, out_file: str | Path, voice: str | None = None
) -> Path:
    """Text -> audio file with macOS `say`. Returns the file path.

    Two rules baked in from the Session 3 debugging session:
    - Always name a voice (default: $ANNOUNCE_VOICE or "Samantha").
      The Mac's default voice rendered silence to file; named
      built-in voices render real audio.
    - Generate WAV / LEI16 @ 44100 directly (a Sonos-friendly format)
      and verify the file is not silent before returning it.
    Raises on non-Mac machines: generation is a Mac job in this
    design (the Mac is the hub).
    """
    if platform.system() != "Darwin":
        raise RuntimeError("TTS generation here uses macOS `say`. Run this on the Mac hub.")
    import os

    chosen = voice or os.environ.get("ANNOUNCE_VOICE") or "Ava"
    out = Path(out_file)
    subprocess.run(
        [
            "say",
            "-v", chosen,
            "--file-format=WAVE",
            "--data-format=LEI16@44100",
            "-o", str(out),
            fix_pronunciation(text),
        ],
        check=True,
        timeout=30,
    )
    assert_not_silent(out)
    return out


def announcement_plan(text: str, announce_volume: int = 40) -> list[str]:
    """The steps, as readable text -- what scripts/announce.py prints
    in dry-run so you can see the pipeline before it touches a speaker."""
    return [
        f"1. Snapshot the Sonos (track, position, queue, volume)",
        f"2. Generate speech audio for: \"{text}\"",
        f"3. Serve the audio file from this Mac over local HTTP",
        f"4. Sonos: set volume {announce_volume}, play the audio URL",
        f"5. Wait for the announcement to finish",
        f"6. Restore the snapshot -- music resumes, volume back to normal",
    ]


_line_server_started = False


def _ensure_line_server() -> None:
    """The speech files live in /tmp and the speaker fetches them
    over HTTP. Starting a fresh server per line (and shutting it
    down after) added a beat of latency to EVERY announcement;
    one persistent quiet server, started once (Nov 3, 2026
    speed pack)."""
    global _line_server_started
    if _line_server_started:
        return
    import functools
    import http.server
    import threading

    class _QuietServer(http.server.ThreadingHTTPServer):
        def handle_error(self, *args):
            pass

    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler, directory="/tmp")
    server = _QuietServer(("0.0.0.0", 8765), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    _line_server_started = True


def restore_with_resume(speaker, snap: Snapshot) -> None:
    """restore_speaker + the Spotify fix: if the announcement
    interrupted a Spotify Connect session, the plain restore
    tries to replay the track URI directly -- the dead 804
    route -- and strands the speaker STOPPED on the speech file
    (the Nov 3, 2026 'music on but nothing playing' bug). When
    the snapshot's track is a Spotify URI, resume via Connect
    instead (app/spotify_connect.resume)."""
    if snap.was_playing and not snap.queue and snap.track_uri \
            and "spotify" in snap.track_uri:
        # A Spotify Connect snapshot (his usual state: music
        # started from his phone): the queue is EMPTY, so the
        # plain restore has nothing to rebuild and its play_uri
        # is the dead 804 route -- Power's greeting ended with
        # his music "playing for a sec, then all blank"
        # (Nov 4, 2026, reproduced in tests/test_server_e2e.py).
        # Re-queue the track itself via ShareLink instead:
        # native, speaker-verified; the song restarts from the
        # top, which beats a dark room.
        try:
            from . import spotify_connect as _sc
            from .sonos_music import try_sharelink
            inner = _sc.sonos_uri_to_spotify(snap.track_uri)
            if inner:
                ok, _msg = try_sharelink(speaker, inner)
                if ok:
                    speaker.volume = snap.volume
                    return
        except Exception:
            pass
    restore_speaker(speaker, snap)
    if snap.was_playing and snap.track_uri and "spotify" in snap.track_uri:
        # Queue-based sources (ShareLink, Favorites) restore
        # natively through the snapshot -- if real content is
        # already playing again, the Connect resume is not just
        # unnecessary, it costs ~5s and could hijack the session.
        try:
            info = speaker.get_current_transport_info()
            uri = (speaker.get_current_track_info() or {}).get("uri") or ""
            if (info.get("current_transport_state") == "PLAYING"
                    and uri and "brina_line" not in uri):
                return
        except Exception:
            pass
        try:
            from . import spotify_connect as _sc
            if _sc.available():
                _sc.resume("Bedroom", _sc.sonos_uri_to_spotify(snap.track_uri))
        except Exception:
            pass


# One lock for the whole room: a mode's spoken line (snapshot ->
# play -> restore) and a music start must never interleave --
# Nov 3, 2026: tapping Work's "Yes" while her question was still
# restoring let the restore stomp the just-started playlist,
# and the fallback replayed her line instead of the music.
import threading as _threading
ROOM_LOCK = _threading.RLock()


# ---------- In-app speaking (mode phrases) ----------

def power_greeting(hour: int | None = None) -> str:
    """The power-on line (his pick B, Nov 2026), time-aware:
    before 10 AM good morning, daytime good afternoon,
    evening welcome home (his daypart spec, Dec 2, 2026)."""
    import datetime as _dt

    h = _dt.datetime.now().hour if hour is None else hour
    if h < 10:
        part = "Good morning"
    elif h < 17:
        part = "Good afternoon"
    else:
        return ("All systems online. Welcome home, Shravan. "
                "How can I help?")
    return (f"All systems online. {part}, Shravan. "
            "How can I help?")


def speak_on_sonos(text: str, volume: int = 35, speaker_ip: str | None = None) -> bool:
    """Speak a line on the first Sonos, restoring whatever was
    playing -- the announce pipeline, callable from the server
    itself (mode activation phrases, Nov 3, 2026). Returns False
    instead of raising when no speaker is reachable, so a mode
    never fails because its voice line couldn't play."""
    import functools
    import http.server
    import socket
    import threading
    import time

    with ROOM_LOCK:
        return _speak_on_sonos_locked(text, volume, speaker_ip)


def _speak_on_sonos_locked(text: str, volume: int = 35,
                           speaker_ip: str | None = None) -> bool:
    try:
        import hashlib
        import socket
        import time

        import soco
        if speaker_ip:
            # Direct address: skips the multi-second discovery
            # shout entirely (the mode-tap lag he kept feeling).
            speaker = soco.SoCo(speaker_ip)
        else:
            speakers = list(soco.discover() or [])
            if not speakers:
                return False
            speaker = speakers[0]
        # Fixed lines (mode phrases) are rendered ONCE and cached;
        # regenerating the same sentence on every tap was most of
        # the post-click delay he felt (Nov 3, 2026).
        import os as _os
        _voice = _os.environ.get("KOKORO_VOICE", "af_heart")
        _speed = _os.environ.get("KOKORO_SPEED", "0.90")
        cache = Path("/tmp") / (
            "brina_line_" + hashlib.sha1(
                f"{_voice}:{_speed}:{text}".encode()).hexdigest()[:12] + ".wav")
        audio = cache if cache.exists() else generate_tts(text, cache)
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.connect(("8.8.8.8", 80))
            ip = sock.getsockname()[0]
        finally:
            sock.close()
        _ensure_line_server()
        try:
            snap = snapshot_speaker(speaker)
            if getattr(snap, "was_playing", False):
                # Duck BEFORE the volume raise: setting speech
                # volume (30) while his song was still playing
                # blasted the music for a beat before the line
                # started (his catch, Nov 4, 2026 live test).
                try:
                    speaker.pause()
                except Exception:
                    pass
            speaker.volume = volume
            try:
                speaker.play_mode = "NORMAL"
            except Exception:
                pass
            # How long is the line? The completion wait below is
            # anchored to it -- see the flicker note.
            import wave as _wave
            try:
                with _wave.open(str(audio)) as w:
                    duration = w.getnframes() / float(w.getframerate())
            except Exception:
                duration = 3.0
            speaker.play_uri(f"http://{ip}:8765/{audio.name}")
            try:
                # Re-assert: a leftover REPEAT_ALL (Sleep rain)
                # that ignored the pre-play set would loop this
                # line forever (his live bug, Dec 2, 2026).
                speaker.play_mode = "NORMAL"
            except Exception:
                pass
            # THE CUT-OFF BUG (Nov 4, 2026): the old wait treated
            # ANY non-PLAYING state as "line finished" -- but a
            # Sonos buffering an HTTP file flickers PLAYING ->
            # TRANSITIONING -> PLAYING mid-line. The restore fired
            # ~1s in ("All sy--", "sle--"), stomping the line and
            # replaying the old music. Now: the line is finished
            # only when STOPPED reads twice in a row, or the
            # file's own duration (+3s cap) has elapsed.
            started = time.time()
            saw_playing = False
            stopped_polls = 0
            while time.time() - started < duration + 3:
                state = speaker.get_current_transport_info().get(
                    "current_transport_state")
                if state == "PLAYING":
                    saw_playing = True
                    stopped_polls = 0
                elif state == "STOPPED":
                    stopped_polls += 1
                    if stopped_polls >= 2 and (
                            saw_playing or time.time() - started > 3):
                        break
                else:  # TRANSITIONING: a flicker, not the end
                    stopped_polls = 0
                time.sleep(0.2)
            restore_with_resume(speaker, snap)
            return True
        except Exception:
            return False
    except Exception:
        return False
