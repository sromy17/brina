"""The Brief, as data -- for the dashboard panel and for speech.

One source of truth: calendar + spoken composition come from
scripts/morning_brief.py (imported, not duplicated); weather and
fixtures get structured forms here for the UI. Every section
degrades gracefully -- a dead source yields None/[], never an
exception to the dashboard.
"""
from __future__ import annotations

import importlib.util
import json
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .fixtures import spoken_time, todays_fixtures

ET = ZoneInfo("America/New_York")
LAT, LON = 36.0025, -78.9059  # Durham, NC

WMO = {
    0: "clear skies", 1: "mostly clear", 2: "partly cloudy", 3: "overcast",
    45: "foggy", 48: "foggy", 51: "light drizzle", 53: "drizzle",
    55: "drizzle", 56: "freezing drizzle", 57: "freezing drizzle",
    61: "light rain", 63: "rain", 65: "heavy rain", 66: "freezing rain",
    67: "freezing rain", 71: "light snow", 73: "snow", 75: "heavy snow",
    77: "snow", 80: "light showers", 81: "showers", 82: "heavy showers",
    85: "snow showers", 86: "snow showers", 95: "thunderstorms",
    96: "thunderstorms with hail", 99: "thunderstorms with hail",
}


def _morning_brief():
    path = Path(__file__).resolve().parent.parent / "scripts" / "morning_brief.py"
    spec = importlib.util.spec_from_file_location("morning_brief", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def weather() -> dict | None:
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={LAT}&longitude={LON}"
        "&current=temperature_2m,weather_code"
        "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
        "&temperature_unit=fahrenheit&timezone=America%2FNew_York"
    )
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "BRINA/1.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.load(r)
        cur, day = d["current"], d["daily"]
        rain = day.get("precipitation_probability_max", [None])[0]
        # 5-day mini forecast for the big-screen weather card
        # (Screen 2.0 spec, Nov 5, 2026). datetime/date arrays
        # come back parallel to the temperature arrays.
        forecast = []
        dates = day.get("time", [])
        for i in range(min(5, len(dates))):
            try:
                dt = datetime.fromisoformat(dates[i])
                forecast.append({
                    "day": dt.strftime("%a").upper(),
                    "high": round(day["temperature_2m_max"][i]),
                    "low": round(day["temperature_2m_min"][i]),
                })
            except Exception:
                pass
        return {
            "temp": round(cur["temperature_2m"]),
            "sky": WMO.get(cur["weather_code"], "unsettled"),
            "high": round(day["temperature_2m_max"][0]),
            "low": round(day["temperature_2m_min"][0]),
            "rain_pct": rain,
            "forecast": forecast,
        }
    except Exception:
        return None


def fixtures() -> list[dict]:
    try:
        out = []
        for f in todays_fixtures():
            out.append({
                "league": f["league"],
                "home": f["home"],
                "away": f["away"],
                "time": spoken_time(f["when"]),
                "tier": f["tier"],
                "label": f["label"],
                "state": f["state"],
            })
        return out
    except Exception:
        return []


def calendar_lines() -> list[str]:
    try:
        return _morning_brief().calendar_lines()
    except Exception:
        return []


_cache: dict = {}
_cache_at: float = 0.0


def brief_data() -> dict:
    # The panel must open instantly (his speed law): league
    # fetches take seconds, so serve a 5-minute cache.
    import time

    global _cache, _cache_at
    if _cache and time.time() - _cache_at < 300:
        return _cache
    _cache = {
        "date": datetime.now(ET).strftime("%A, %B ") + str(datetime.now(ET).day),
        "weather": weather(),
        "fixtures": fixtures(),
        "calendar": calendar_lines(),
    }
    _cache_at = time.time()
    return _cache


def brief_text() -> str:
    """The spoken Morning Brief (the script's own composition)."""
    return _morning_brief().compose()


def day_ahead_lines() -> list[str]:
    """The spoken 'day ahead' block compose() appends
    before its sign-off: the futures read on what the day
    looks like, the mortgage + townhouse lookout, what's
    coming up, and a deeper tech pass -- the stories get
    a real sentence each, not just headlines."""
    out = []
    try:
        from .markets import futures, mortgage_rate
        fut = futures()
        es = fut.get("ES")
        if es:
            chg = float(es.get("change_pct") or 0)
            if chg > 0.15:
                out.append("Futures are pointing up overnight. "
                           f"The S and P is up about {abs(chg):.1f} "
                           "percent, so the day is leaning green "
                           "at the open.")
            elif chg < -0.15:
                out.append("Futures are pointing down overnight. "
                           f"The S and P is down about {abs(chg):.1f} "
                           "percent, so the day is leaning red "
                           "at the open.")
            else:
                out.append("Futures are flat this morning. The "
                           "market is waiting for a reason to move.")
        bits = []
        mr = mortgage_rate()
        if mr:
            bits.append("the 30-year mortgage rate is at "
                        f"{float(mr['rate']):.2f} percent")
        tnx = fut.get("TNX")
        if tnx:
            bits.append("the ten-year treasury sits at "
                        f"{float(tnx['price']):.2f} percent")
        if bits:
            out.append("For the townhouse watch: " +
                       ", and ".join(bits) + ".")
    except Exception:
        pass
    try:
        from .lookout import items as lookout_items
        lk = [i["text"] for i in lookout_items(3)]
        if lk:
            out.append("On the lookout: " + ". ".join(lk) + ".")
    except Exception:
        pass
    try:
        from .inbox import digest
        dg = [i["text"] for i in digest(3)]
        if dg:
            out.append("Coming up: " + ". ".join(dg) + ".")
    except Exception:
        pass
    try:
        from .brief_extras import tech_headlines_rich
        deep = []
        for r in tech_headlines_rich(3):
            d = (r.get("desc") or "").strip()
            if d:
                if len(d) > 200:
                    d = d[:200].rsplit(" ", 1)[0]
                deep.append(f"{r['title']}. {d}")
        if deep:
            out.append("More on tech: " + " ".join(deep))
    except Exception:
        pass
    return out


def payday_line(today=None) -> str | None:
    """Payday radar, spoken (Dec 2, 2026, his ask): on the
    day -- 'today is payday, check your checking account';
    ahead of it -- the countdown."""
    try:
        import datetime as _dt

        from .paydays import items as _pay_items

        today = today or _dt.date.today()
        its = _pay_items(today)
        pays = [i for i in its if i.get("kind") == "payday"
                and "Bonus" not in (i.get("text") or "")]
        bonus = [i for i in its if "Bonus" in (i.get("text") or "")]
        for i in pays:
            if _dt.date.fromisoformat(i["date"]) == today:
                line = ("Today is payday -- $2,295 landing. "
                        "Make sure to check your checking account.")
                if bonus and abs((_dt.date.fromisoformat(
                        bonus[0]["date"]) - today).days) <= 4:
                    line += (" And your December bonus lands "
                             "right after the fifteenth.")
                return line
        for i in pays:
            d = _dt.date.fromisoformat(i["date"])
            if d > today:
                days = (d - today).days
                when = ("tomorrow" if days == 1 else
                        f"in {days} days, on {d.strftime('%A')}")
                return f"Payday is {when} -- $2,295 coming."
    except Exception:
        pass
    return None


def market_day_line() -> str | None:
    """'The market opened...' for the afternoon brief: the
    S&P's day move plus his VTI, from the same Yahoo data
    the board draws."""
    try:
        import datetime as _dt

        from zoneinfo import ZoneInfo

        from .markets import benchmark_spark, get_markets

        _spark, sp_chg = benchmark_spark()
        if sp_chg is None:
            return None

        def _dir(c):
            if c > 0.05:
                return f"up {abs(c):.1f} percent"
            if c < -0.05:
                return f"down {abs(c):.1f} percent"
            return "basically flat"

        vti = next((q for q in get_markets()
                    if q.get("symbol") == "VTI"), None)
        hour = _dt.datetime.now(ZoneInfo("America/New_York")).hour
        lead = ("The market opened and is moving"
                if hour < 16 else "Markets are closed for the day")
        line = f"{lead}: the S and P is {_dir(float(sp_chg))}"
        if vti:
            line += (f", and your V T I is "
                     f"{_dir(float(vti.get('change_pct') or 0))}")
        return line + "."
    except Exception:
        return None
