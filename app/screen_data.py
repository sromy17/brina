"""The big-screen data feed -- what the BRINA Screen Roku
channel renders (Session 5, Track B, Nov 5, 2026).

One JSON document, assembled from sources that already exist:
the brief (weather / fixtures / calendar), the live scores
engine, the room-mode choreography state, and the Sonos'
now-playing state (passed in by the route, which owns the
adapter registry). Every section degrades to empty/null on
its own -- the channel draws what it gets and never waits on
a dead source. The channel polls this every 60 seconds; the
clock it draws natively on the Roku itself.

Screen 2.0 (his Apple-grade spec, Nov 5): the feed carries
the four glass cards' worth of data -- Up Next (calendar),
Weather (current + 5-day), Teams (live scores), Now Playing
(Sonos track + art) -- plus the status pill's room state.
"""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")


def _scores() -> list[dict]:
    try:
        from .fixtures import todays_scores
        out = []
        for s in todays_scores()[:4]:
            out.append({
                "league": s.get("league", ""),
                "home": s.get("home", ""),
                "away": s.get("away", ""),
                "home_score": s.get("home_score", ""),
                "away_score": s.get("away_score", ""),
                "state": s.get("state", ""),
                "detail": s.get("detail", ""),
                "clock": s.get("clock", ""),
                "time": s.get("time_label", ""),
                "mine": bool(s.get("mine")),
                "label": s.get("label", ""),
            })
        return out
    except Exception:
        return []


def _wallpapers() -> list[str]:
    """Aerial files present in static/screen, in rotation
    order. His picks download straight from Apple into that
    folder (Nov 5, 2026); whatever is there joins the
    rotation, no restart needed. The procedural loop is the
    fallback when no aerials exist yet."""
    try:
        from pathlib import Path
        folder = Path(__file__).resolve().parent.parent / "static" / "screen"
        found = sorted(p.name for p in folder.glob("aerial-*.mov"))
        if found:
            return [f"/static/screen/{name}" for name in found]
    except Exception:
        pass
    return ["/static/screen/wallpaper.mp4"]


_DARK_SCENES = ("03-greenland", "20-hong-kong")


def _wallpaper_themes(wps: list[str]) -> list[str]:
    """Per-scene brightness tag, parallel to wallpapers
    (Screen 2.4): the channel deepens its text scrims over
    bright scenes (snow, day cities) and relaxes them over
    dark ones (night scenes, the fallback loop)."""
    out = []
    for w in wps:
        if w.endswith("wallpaper.mp4") or any(k in w for k in _DARK_SCENES):
            out.append("dark")
        else:
            out.append("bright")
    return out


# Image targets for the /api/screen/proxy route (Screen
# 2.6): the channel never sees third-party URLs -- the feed
# references images by key and the Mac fetches + re-serves
# them, the same trick as the album-art proxy.
_IMG: dict = {}


def image_target(key: str) -> str:
    return _IMG.get(key, "")


_OG_CACHE: dict = {}


def _og_image(page_url: str) -> str:
    """The article page's og:image (its main picture), or
    "". Cached per URL; short timeout, first 256KB only --
    a slow publisher must never stall the feed."""
    if page_url in _OG_CACHE:
        return _OG_CACHE[page_url]
    import re as _re
    import urllib.request as _u
    img = ""
    try:
        req = _u.Request(page_url,
                         headers={"User-Agent": "BRINA/1.0"})
        with _u.urlopen(req, timeout=6) as r:
            raw = r.read(262144).decode("utf-8", "replace")
        m = (_re.search(r'property="og:image"\s+content="([^"]+)"', raw)
             or _re.search(r'content="([^"]+)"\s+property="og:image"', raw))
        if m:
            img = m.group(1)
    except Exception:
        img = ""
    _OG_CACHE[page_url] = img
    return img


def _headlines() -> dict:
    """Knicks + Chelsea stories for the screen's faces --
    rich since 2.6: headline + summary + photo, because the
    alert format he loved (Nov 6) is a story, not a line."""
    try:
        from .news import get_news
        out = {}
        for team, arts in (get_news() or {}).items():
            items = []
            for a in arts[:3]:
                if not a.get("headline"):
                    continue
                items.append({
                    "headline": a.get("headline", ""),
                    "description": a.get("description", ""),
                    "image": a.get("image", ""),
                })
            out[team] = items
            if items and items[0].get("image"):
                _IMG[team.lower() + "0"] = items[0]["image"]
        return out
    except Exception:
        return {}


def _daily() -> dict:
    """Today's word + fun fact, structured for the screen
    (the spoken brief uses brief_extras' sentence forms;
    same banks, same day seed)."""
    try:
        from . import brief_extras as bx
        seed = bx._day_seed()
        if seed % 2 == 0:
            term, definition, usage = bx.WORD_BANK[
                (seed // 2) % len(bx.WORD_BANK)]
        else:
            term, definition, usage = bx.WORK_BANK[
                (seed // 2) % len(bx.WORK_BANK)]
        return {"term": term, "definition": definition,
                "usage": usage,
                "fact": bx.FACT_BANK[seed % len(bx.FACT_BANK)]}
    except Exception:
        return {}


def _markets() -> list[dict]:
    try:
        from .markets import get_markets
        return get_markets()
    except Exception:
        return []

_WARM_KEYS = ("china", "los-angeles", "liwa", "canyon",
              "yosemite", "dunes", "scotland", "hawaii")


def _wallpaper_moods(wps: list[str]) -> list[dict]:
    """Per-scene accent family + brightness, parallel to
    wallpapers (Screen 2.5, Nov 6): the accent thread adapts
    to the scene -- Apple systemOrange on warm scenes (the
    China terraces / Great Wall / golden-hour set), the
    Apple cool palette (systemBlue) on cool ones (ice,
    night cities). His call, Nov 6: "adaptive -- gold on
    warm scenes, Apple on cool", warm thread = systemOrange
    so the whole system stays Apple colors."""
    themes = _wallpaper_themes(wps)
    out = []
    for w, t in zip(wps, themes):
        fam = "warm" if any(k in w for k in _WARM_KEYS) else "cool"
        out.append({"family": fam, "dark": t == "dark"})
    return out


def _tech() -> list[dict]:
    """Tech headlines for the faces: the Hacker News tech
    filter from brief_extras, normalized to {title, source}
    -- and since 2.6 each story carries its article's main
    picture (og:image), proxied under key tech<i>."""
    try:
        from .brief_extras import tech_headlines_rich
        out = []
        for i, it in enumerate(tech_headlines_rich(limit=6)):
            if not it.get("title"):
                continue
            img = _og_image(it.get("url") or "")
            if img:
                _IMG[f"tech{i}"] = img
            out.append({"title": it.get("title", ""),
                        "source": "Hacker News",
                        "image": f"tech{i}" if img else ""})
        return out
    except Exception:
        return []

def _img_stamps() -> dict:
    """Per-slot content stamps: when a story changes under a
    stable proxy key, the stamp changes and the channel
    re-fetches with a cache-buster."""
    import zlib
    tech = _IMG.get("tech0", "")
    team = _IMG.get("chelsea0", "") or _IMG.get("knicks0", "")
    # mod 100000 on purpose: the channel reads these with
    # StrI(), and a raw crc32 overflows BrightScript's
    # 32-bit integer -- a small stamp still changes whenever
    # the story under the key changes.
    return {
        "tech": zlib.crc32(tech.encode()) % 100000 if tech else 0,
        "team": zlib.crc32(team.encode()) % 100000 if team else 0,
    }

def build(mode_status: dict | None = None,
          now_playing: dict | None = None) -> dict:
    from .brief import brief_data

    try:
        b = brief_data()
    except Exception:
        b = {"date": "", "weather": None, "fixtures": [], "calendar": []}
    status = mode_status or {}
    wps = _wallpapers()
    return {
        "app": "BRINA Screen",
        "version": 2,
        "date": b.get("date") or datetime.now(ET).strftime("%A, %B %-d"),
        "weather": b.get("weather"),
        "fixtures": [
            {
                "league": f.get("league", ""),
                "time": f.get("time", ""),
                "label": f.get("label", ""),
                "mine": f.get("tier") == "mine",
                "text": (f"{f.get('away', '')} at {f.get('home', '')}"
                         + (f" · {f['label']}" if f.get("label") else "")),
            }
            for f in (b.get("fixtures") or [])
        ],
        "scores": _scores(),
        "calendar": list(b.get("calendar") or [])[:4],
        "now_playing": now_playing,
        "wallpapers": wps,
        "wallpaper_themes": _wallpaper_themes(wps),
        "headlines": _headlines(),
        "daily": _daily(),
        "markets": _markets(),
        "tech": _tech(),
        "img_stamps": _img_stamps(),
        "wallpaper_moods": _wallpaper_moods(wps),
        "room": {
            "mode": status.get("mode"),
            "stage": status.get("stage", "idle"),
        },
    }
