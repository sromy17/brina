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


_DEFAULT_ROUTINE = [
    {"name": "Quad sets", "detail": "2x10", "group": "knee"},
    {"name": "Heel slides", "detail": "2x10", "group": "knee"},
    {"name": "Straight-leg raises", "detail": "2x10", "group": "knee"},
    {"name": "Glute bridges", "detail": "2x12", "group": "knee"},
    {"name": "Standing calf raises", "detail": "2x12", "group": "knee"},
    {"name": "Push-ups", "detail": "3x8", "group": "upper"},
    {"name": "DB floor press", "detail": "2x10", "group": "upper"},
    {"name": "DB curls", "detail": "3x10", "group": "upper"},
    {"name": "DB hammer curls", "detail": "2x10", "group": "upper"},
    {"name": "DB overhead press", "detail": "2x10", "group": "upper"},
    {"name": "DB rows", "detail": "2x10", "group": "upper"},
    {"name": "DB wrist curls", "detail": "2x12", "group": "upper"},
]


def _workouts() -> list[dict]:
    out = []
    try:
        from .workout import completed_today
        done = completed_today()
    except Exception:
        done = set()
    cfg_list = _config().get("workouts") or []
    if not cfg_list:
        cfg_list = _DEFAULT_ROUTINE
    for w in cfg_list:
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


_HOURLY_CACHE = {"at": 0.0, "data": None}


def _hourly() -> dict:
    """Today's hourly temps + rain odds (Open-Meteo) for
    the header curve. Cached 30 min; degrades to empty."""
    import time as _time
    if _HOURLY_CACHE["data"] and _time.time() - _HOURLY_CACHE["at"] < 1800:
        return _HOURLY_CACHE["data"]
    try:
        import urllib.request as _u
        url = ("https://api.open-meteo.com/v1/forecast"
               "?latitude=36.0025&longitude=-78.9059"
               "&hourly=temperature_2m,precipitation_probability"
               "&forecast_days=1&temperature_unit=fahrenheit"
               "&timezone=America%2FNew_York")
        req = _u.Request(url, headers={"User-Agent": "BRINA/1.0"})
        with _u.urlopen(req, timeout=10) as r:
            d = json.load(r)
        h = d.get("hourly") or {}
        out = {
            "temps": [float(v) if v is not None else 0.0
                      for v in (h.get("temperature_2m") or [])[:24]],
            "rain": [float(v) if v is not None else 0.0
                     for v in (h.get("precipitation_probability") or [])[:24]],
        }
        _HOURLY_CACHE.update(at=_time.time(), data=out)
        return out
    except Exception:
        return _HOURLY_CACHE["data"] or {"temps": [], "rain": []}


def _weather() -> dict | None:
    try:
        from .brief import weather
        w = weather()
    except Exception:
        return None
    if w is not None:
        try:
            w = dict(w)
            w["hourly"] = _hourly()
        except Exception:
            pass
    return w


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
        from .paydays import items as payday_items
        out = out + payday_items()
        out.sort(key=lambda r: r.get("date") or "9999")
    except Exception:
        pass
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
        from .brief_extras import team_form_seq
        for sc in scores:
            if not sc.get("mine"):
                continue
            names = ((sc.get("home") or "") + " "
                     + (sc.get("away") or ""))
            key = ("Knicks" if "Knicks" in names else
                   "Chelsea" if "Chelsea" in names else None)
            if key:
                seq = team_form_seq(key)
                if seq:
                    sc["form"] = seq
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
        return tech_headlines_rich(8)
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
        return activity_days(35)
    except Exception:
        return []


def _spending():
    """Remy's Updates (Dec 2, 2026, his ask): yesterday's
    spend + the budget cycle's category split for the
    board's donut, from spending.json -- a CFO-fed file
    like money_stats.json. Categories fold to top 5 +
    Other so the legend never overflows."""
    try:
        import json as _json
        import pathlib as _pl

        path = (_pl.Path(__file__).resolve().parent.parent
                / "spending.json")
        data = _json.loads(path.read_text())
        cats = sorted(data.get("categories") or [],
                      key=lambda c: -(c.get("amount") or 0))
        if len(cats) > 6:
            other = sum(c.get("amount") or 0 for c in cats[5:])
            cats = cats[:5] + [
                {"name": "Other", "amount": round(other, 2)}]
        data["categories"] = cats
        return data
    except Exception:
        return None


def _word_today():
    try:
        from .brief_extras import word_today

        return word_today()
    except Exception:
        return None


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
        "time": now.strftime("%H:%M"),
        "is_morning": 5 <= now.hour < 14,
        "daypart": ("morning" if 5 <= now.hour < 10 else
                    "day" if 10 <= now.hour < 22 else "night"),
        "word": _word_today(),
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
        "ticker": _ticker(),
        "ticker_mortgage": _ticker_mortgage(),
        "benchmark_spark": _benchmark()[0],
        "benchmark_change": _benchmark()[1],
        "mortgage": _mortgage(),
        "ticker_news": _ticker_news(),
        "workout_week": _workout_week(),
        "workout_streak": _workout_streak(),
        "money": _money(),
        "spending": _spending(),
        "sectors": _sectors(),
        "series": _series(),
        "activity": _activity(),
        "activity_days": _activity_days(),
        "mode": (room_status or {}).get("mode", ""),
        "now_playing": now_playing,
    }


def _pct(v) -> str:
    try:
        return f"{float(v):+.2f}%"
    except Exception:
        return ""


def _ticker() -> str:
    """One-line market wire for the ticker band: overnight
    futures, the 10-year yield, the VIX."""
    try:
        from .markets import futures
        fut = futures()
    except Exception:
        fut = {}
    head = []
    for key, label in (("ES", "S&P"), ("NQ", "NASDAQ"), ("YM", "DOW")):
        q = fut.get(key)
        if q:
            head.append(f"{label} {_pct(q.get('change_pct'))}")
    tail = []
    tnx = fut.get("TNX")
    if tnx:
        tail.append(f"10Y {float(tnx['price']):.2f}%")
    vix = fut.get("VIX")
    if vix:
        tail.append(f"VIX {float(vix['price']):.1f}")
    parts = []
    if head:
        parts.append("FUTURES  " + "  ·  ".join(head))
    if tail:
        parts.append("  ·  ".join(tail))
    return "      ".join(parts)


def _ticker_news() -> str:
    try:
        titles = [x.get("title", "") for x in _tech()
                  if x.get("title")]
    except Exception:
        titles = []
    if not titles:
        return ""
    return "TECH  " + "   ·   ".join(x[:64] for x in titles[:4])


def _workout_days() -> set:
    """Days with any logged work: the workout log plus
    workout_seed.json (days he reports to Remy directly,
    e.g. the Sun-Tue streak before the log caught up)."""
    days = set()
    try:
        from .workout import _load
        log = _load() or {}
        for day, entry in log.items():
            if (entry or {}).get("completed") or (entry or {}).get("camera"):
                days.add(day)
    except Exception:
        pass
    try:
        seed = json.loads((Path(__file__).resolve().parent.parent
                           / "workout_seed.json").read_text())
        for d in seed.get("extra_days", []):
            days.add(d)
    except Exception:
        pass
    # His reported Sun-Tue streak (Nov 29 - Dec 1, 2026),
    # baked in so it holds even without the seed file.
    days.update({"2026-11-29", "2026-11-30", "2026-12-01"})
    return days


def _workout_week() -> dict:
    """Days with any logged work this Mon-Sun week."""
    try:
        from datetime import timedelta
        days = _workout_days()
        today = datetime.now(ET).date()
        monday = today - timedelta(days=today.weekday())
        done = sum(1 for i in range(7)
                   if (monday + timedelta(days=i)).isoformat() in days)
        return {"done": done, "goal": 5}
    except Exception:
        return {"done": 0, "goal": 5}


def _workout_streak() -> int:
    """Consecutive logged days ending today (or yesterday
    -- the streak is alive until a full day is missed)."""
    try:
        from datetime import timedelta
        days = _workout_days()
        today = datetime.now(ET).date()
        cur = today if today.isoformat() in days else today - timedelta(days=1)
        n = 0
        while cur.isoformat() in days:
            n += 1
            cur -= timedelta(days=1)
        return n
    except Exception:
        return 0

def _benchmark():
    try:
        from .markets import benchmark_spark
        return benchmark_spark()
    except Exception:
        return [], 0.0


def _mortgage():
    try:
        from .markets import mortgage_rate
        return mortgage_rate() or {}
    except Exception:
        return {}


def _ticker_mortgage() -> str:
    """The small-corner mortgage watch: 30Y rate, the 10Y,
    and the townhouse lookout, in one ticker line."""
    bits = []
    mr = _mortgage()
    if mr.get("rate"):
        bits.append(f"30Y FIXED {float(mr['rate']):.2f}%")
    try:
        from .markets import futures
        tnx = futures().get("TNX")
        if tnx:
            bits.append(f"10Y {float(tnx['price']):.2f}%")
    except Exception:
        pass
    try:
        from .lookout import items as lookout_items
        bits += [i["text"] for i in lookout_items(3)]
    except Exception:
        pass
    if not bits:
        return ""
    return "MORTGAGE WATCH  " + "  ·  ".join(bits)


def _money() -> dict:
    try:
        from .money import snapshot
        return snapshot()
    except Exception:
        return {}


def _sectors() -> list:
    try:
        from .markets import sectors
        return sectors()
    except Exception:
        return []



def _candles_for(sym: str) -> list:
    try:
        from .markets import candles
        return candles({"BTC": "BTC-USD"}.get(sym, sym))
    except Exception:
        return []


def _series() -> list:
    """Big-chart face data: his five rows plus the S&P
    (via the ES future), each with its month spark."""
    out = []
    for row in _markets():
        out.append({"symbol": row.get("symbol", ""),
                    "price": row.get("price"),
                    "change_pct": row.get("change_pct"),
                    "spark": row.get("spark") or [],
                    "day_high": row.get("day_high"),
                    "day_low": row.get("day_low"),
                    "candles": _candles_for(row.get("symbol", ""))})
    try:
        from .markets import futures
        es = futures().get("ES")
        if es:
            out.append({"symbol": "S&P 500",
                        "price": es.get("price"),
                        "change_pct": es.get("change_pct"),
                        "spark": es.get("spark") or [],
                        "day_high": es.get("day_high"),
                        "day_low": es.get("day_low"),
                        "candles": _candles_for("ES=F")})
    except Exception:
        pass
    return out
