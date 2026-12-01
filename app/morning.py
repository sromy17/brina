"""Morning Mode payload (Dec 1, 2026) -- the detailed morning
display Shravan asked for: weather, today's meetings, the
morning workout list, his watchlist, sports, tech, all in one
document the Roku channel and the phone page both render.

Assembled ONLY from sources that already exist and are
already trusted (the screen_data pattern): brief weather +
calendar lines, markets.get_markets (QQQM/VXUS/SPY with
sparklines), the scores engine, team + tech headlines. Every
section degrades on its own; a dead source never blanks the
morning.

Meetings: Google Calendar via brief.calendar_lines() first.
If the feed comes back empty, the hard-coded fallback in
morning_config.json bridges it (his explicit call, Dec 1,
2026) and the payload SAYS which source fed it -- fallback
data never poses as live data.
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
_CONFIG = Path(__file__).resolve().parent.parent / "morning_config.json"


def _config() -> dict:
    try:
        return json.loads(_CONFIG.read_text())
    except Exception:
        return {}


def _greeting(now: datetime) -> str:
    h = now.hour
    if h < 5:
        return "Still up"
    if h < 12:
        return "Good Morning"
    if h < 17:
        return "Good Afternoon"
    return "Good Evening"


def _meetings() -> tuple[list[dict], str]:
    try:
        from .brief import calendar_lines
        lines = [l for l in calendar_lines() if l and l.strip()]
    except Exception:
        lines = []
    if lines:
        out = []
        for line in lines:
            m = re.match(r"^(\d{1,2}:\d{2}\s*[AP]M)\s*[—–-]?\s*(.*)$",
                         line.strip(), re.I)
            if m:
                out.append({"time": m.group(1), "title": m.group(2) or line})
            else:
                out.append({"time": "", "title": line})
        return out, "calendar"
    fallback = _config().get("meetings_fallback") or []
    if fallback:
        today = datetime.now().strftime("%Y-%m-%d")
        dated = [f for f in fallback
                 if not f.get("date") or f.get("date") == today]
        if dated:
            return ([{"time": f.get("time", ""), "title": f.get("title", "")}
                     for f in dated], "fallback")
    return [], "none"


def _workouts() -> list[dict]:
    out = []
    try:
        from .workout import completed_today
        done = completed_today()
    except Exception:
        done = set()
    for w in (_config().get("workouts") or []):
        name = w.get("name", "")
        is_done = name in done
        detail = w.get("detail", "")
        if is_done:
            # The Roku Morning face renders name + detail
            # verbatim, so the done mark rides the detail --
            # the name itself stays clean for matching.
            detail = ("\u2713 Done \u00b7 " + detail) if detail else "\u2713 Done"
        out.append({"name": name, "detail": detail, "done": is_done, "group": w.get("group", "knee")})
    return out


def wake_config() -> dict:
    return _config().get("wake") or {}


def save_wake_config(patch: dict) -> dict:
    import json as _json
    cfg = _config()
    wake = dict(cfg.get("wake") or {})
    for key in ("enabled", "time", "days", "channel", "brief"):
        if key in patch:
            wake[key] = patch[key]
    cfg["wake"] = wake
    try:
        _CONFIG.write_text(_json.dumps(cfg, indent=2))
    except Exception:
        pass
    return wake


def _weather() -> dict | None:
    try:
        from .brief import weather
        return weather()
    except Exception:
        return None


def _markets() -> list[dict]:
    try:
        from .markets import get_markets
        return get_markets()
    except Exception:
        return []

def _inbox() -> list[dict]:
    try:
        from .inbox import digest
        out = digest()
    except Exception:
        out = []
    try:
        from .lookout import items as lookout_items
        out = out + lookout_items()
    except Exception:
        pass
    return out


def _portfolio() -> tuple[list, float]:
    try:
        from .markets import portfolio_spark
        return portfolio_spark()
    except Exception:
        return [], 0.0


def _sports() -> dict:
    scores, headlines = [], []
    try:
        from .screen_data import _scores
        scores = _scores()
    except Exception:
        pass
    try:
        from .news import get_news
        for team, items in (get_news() or {}).items():
            for it in (items or [])[:2]:
                if (it.get("headline") or "").strip():
                    headlines.append({"team": team,
                                      "headline": it["headline"],
                                      "link": it.get("link", "")})
    except Exception:
        pass
    return {"scores": scores, "headlines": headlines}


def _tech() -> list[dict]:
    try:
        from .brief_extras import tech_headlines_rich
        return tech_headlines_rich(5)
    except Exception:
        return []


def _activity() -> list:
    """Recent GitHub commits for the RECENT CHANGES strip --
    degrades to [] offline, never blocks the morning."""
    try:
        from .github_activity import recent_commits
        return recent_commits(5)
    except Exception:
        return []


def _activity_days() -> list:
    try:
        from .github_activity import activity_days
        return activity_days(14)
    except Exception:
        return []


def build_morning(room_status: dict | None = None,
                  now_playing: dict | None = None) -> dict:
    now = datetime.now(ET)
    meetings, source = _meetings()
    workouts = _workouts()
    return {
        "kind": "morning",
        "greeting": _greeting(now),
        "name": "Shravan",
        "date": now.strftime("%A, %B ") + str(now.day),
        "time": now.strftime("%I:%M %p").lstrip("0"),
        "is_morning": 5 <= now.hour < 12,
        "weather": _weather(),
        "meetings": meetings,
        "meetings_source": source,
        "workouts": workouts,
        "workout_progress": {
            "done": sum(1 for w in workouts if w["done"]),
            "total": len(workouts)},
        "markets": _markets(),
        "portfolio_spark": _portfolio()[0],
        "portfolio_change": _portfolio()[1],
        "inbox": _inbox(),
        "sports": _sports(),
        "tech": _tech(),
        "activity": _activity(),
        "activity_days": _activity_days(),
        "mode": (room_status or {}).get("mode", ""),
        "now_playing": now_playing,
    }
