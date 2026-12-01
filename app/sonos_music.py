"""Sonos-native Spotify playback -- the researched routes.

Research verdict (Nov 3, 2026, sourced in BRINA.md): the
Spotify Web API CANNOT start playback on a Sonos speaker --
Sonos is a restricted Connect device (Home Assistant's Spotify
docs say it outright; Spotify staff confirm). Hand-built
x-sonos-spotify URIs were also malformed (sid=231 belongs to
neither numbering scheme). The routes that work are the
speaker's own:

  1. Sonos Favorite -- an object the Sonos app created, carrying
     the correct service binding. add_to_queue(favorite.reference).
  2. ShareLink (soco.plugins.sharelink) -- builds the
     x-rincon-cpcontainer URI + SA_RINCON DIDL the way Home
     Assistant's Sonos integration does. No setup needed.
  3. Spotify Connect -- legacy last resort; occasionally answers
     when a session happens to be warm.

Every attempt is verified against the SPEAKER (transport state
+ a real track title via SoCo), never against the cloud.
"""
from __future__ import annotations

import time


def _enable_shuffle(speaker) -> None:
    """Playlists start at track 1 every time otherwise -- he
    asked for shuffle so different songs greet different
    sessions (Nov 4, 2026). SHUFFLE_NOREPEAT: random order,
    no repeats until the playlist cycles."""
    try:
        speaker.play_mode = "SHUFFLE_NOREPEAT"
    except Exception:
        pass


def _speaker_playing(speaker, wait: float = 6.0) -> tuple[bool, str]:
    deadline = time.time() + wait
    while time.time() < deadline:
        try:
            info = speaker.get_current_transport_info()
            track = speaker.get_current_track_info()
            title = (track.get("title") or "").strip()
            uri = track.get("uri") or ""
            if (info.get("current_transport_state") == "PLAYING"
                    and title and "brina_line" not in uri):
                return True, title
        except Exception:
            pass
        time.sleep(0.5)
    return False, ""


def try_favorite(speaker, names) -> tuple[bool, str]:
    try:
        favs = speaker.music_library.get_sonos_favorites()
    except Exception as e:
        return False, f"favorites unreadable: {e}"
    match = None
    for f in favs or []:
        title = getattr(f, "title", "") or ""
        if any(n.lower() in title.lower() for n in names):
            match = f
            break
    if match is None:
        return False, ("no matching Sonos Favorite -- create "
                       "'BRINA Relax' / 'BRINA Workout' / 'BRINA Work' "
                       "in the Sonos app")
    try:
        speaker.clear_queue()
        speaker.add_to_queue(match.reference)
        _enable_shuffle(speaker)
        speaker.play_from_queue(0)
    except Exception as e:
        return False, f"favorite enqueue failed: {e}"
    ok, title = _speaker_playing(speaker)
    if ok:
        return True, f"playing {title!r} via Sonos Favorite {match.title!r}"
    return False, "favorite queued but the speaker did not start"


def try_sharelink(speaker, link: str) -> tuple[bool, str]:
    try:
        from soco.plugins.sharelink import ShareLinkPlugin
    except Exception as e:
        return False, f"ShareLink unavailable in this SoCo: {e}"
    try:
        coord = speaker.group.coordinator if speaker.group else speaker
        plugin = ShareLinkPlugin(coord)
        coord.clear_queue()
        pos = plugin.add_share_link_to_queue(link)
        _enable_shuffle(coord)
        coord.play_from_queue(max(int(pos) - 1, 0))
    except Exception as e:
        return False, f"sharelink failed: {e}"
    ok, title = _speaker_playing(coord)
    if ok:
        return True, f"playing {title!r} via ShareLink"
    return False, "sharelink queued but the speaker did not start"


def try_connect(speaker, uri: str) -> tuple[bool, str]:
    try:
        from . import spotify_connect
        if not spotify_connect.available():
            return False, "no Spotify token on file"
        return spotify_connect.play(uri, speaker.player_name or "Bedroom")
    except Exception as e:
        return False, f"connect failed: {e}"


def play_music(speaker, uri: str, favorite_names=()) -> tuple[bool, str]:
    """The chain: Favorite -> ShareLink -> Connect. First
    speaker-verified success wins; failures accumulate into one
    explainable message for the server log. Runs under the room
    lock so it can never interleave with an announcement's
    snapshot/restore (see app/announce.py)."""
    from .announce import ROOM_LOCK
    with ROOM_LOCK:
        return _play_music_locked(speaker, uri, favorite_names)


def _play_music_locked(speaker, uri: str, favorite_names=()) -> tuple[bool, str]:
    attempts = []
    if favorite_names:
        ok, msg = try_favorite(speaker, favorite_names)
        if ok:
            return True, msg
        attempts.append(f"favorite: {msg}")
    ok, msg = try_sharelink(speaker, uri)
    if ok:
        return True, msg
    attempts.append(f"sharelink: {msg}")
    ok, msg = try_connect(speaker, uri)
    if ok:
        return True, msg + " (via Connect)"
    attempts.append(f"connect: {msg}")
    return False, " | ".join(attempts)
