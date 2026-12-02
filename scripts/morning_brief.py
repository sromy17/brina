#!/usr/bin/env python3
"""The Morning Brief -- BRINA tells Shravan his day, out loud.

    python scripts/morning_brief.py            # dry run: print the brief
    python scripts/morning_brief.py --sonos    # speak it on the Sonos

Sections (each degrades gracefully if its source is unreachable):
  - Weather: Open-Meteo for Durham, NC. Free, no key.
  - His teams: Knicks (NBA) and Chelsea (Premier League) fixtures
    from ESPN's public scoreboards. Free, no key.
  - Calendar: Google Calendar via the SECRET iCal feed(s) in
    $BRINA_CALENDAR_ICS (comma-separated URLs). The secret address
    is a credential: it lives in his terminal env only, never in
    this repo, never in chat. Unset = the brief skips the section.
    Recurrence: RRULE expansion added Nov 6, 2026 (DAILY /
    WEEKLY / MONTHLY / YEARLY with INTERVAL, COUNT, UNTIL,
    BYDAY, BYMONTHDAY, EXDATE) -- v1 only matched the literal
    DTSTART date, which hid every recurring event (like a
    Mon-Fri work block) after its first occurrence.

Speech goes through the proven announce pipeline (snapshot ->
generate -> serve -> play -> restore), exactly like the arrival
greeting.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.request
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))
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


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "BRINA/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "BRINA/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read().decode("utf-8", "replace")


def weather_line() -> str | None:
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={LAT}&longitude={LON}"
        "&current=temperature_2m,weather_code"
        "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
        "&temperature_unit=fahrenheit&timezone=America%2FNew_York"
    )
    d = fetch_json(url)
    cur, day = d["current"], d["daily"]
    sky = WMO.get(cur["weather_code"], "unsettled")
    line = (
        f"Weather in Durham: {round(cur['temperature_2m'])} degrees and {sky} now. "
        f"High of {round(day['temperature_2m_max'][0])}, "
        f"low of {round(day['temperature_2m_min'][0])}."
    )
    rain = day.get("precipitation_probability_max", [None])[0]
    if rain is not None:
        line += (" No rain expected today." if rain == 0 else
                 f" There's a {rain} percent chance of rain.")
    return line


def weather_rest_line() -> str | None:
    """Afternoon variant (Dec 2, 2026, his spec): not the
    whole day -- the REST of it. Temps from now to tonight
    plus the rain chance still ahead."""
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={LAT}&longitude={LON}"
        "&current=temperature_2m,weather_code"
        "&hourly=temperature_2m,precipitation_probability"
        "&temperature_unit=fahrenheit"
        "&timezone=America%2FNew_York&forecast_days=2"
    )
    d = fetch_json(url)
    now = datetime.now(ET)
    h = now.hour
    temps = d["hourly"]["temperature_2m"]
    rain = d["hourly"].get("precipitation_probability") or []
    rest = [t for t in temps[h:24] if t is not None]
    cur = round(d["current"]["temperature_2m"])
    line = f"For the rest of today in Durham: {cur} degrees now"
    if rest:
        line += f", topping out around {round(max(rest))}"
    if len(temps) > 20 and temps[20] is not None:
        line += f", and down to about {round(temps[20])} by tonight"
    line += "."
    ahead = [r for r in rain[h:24] if r is not None]
    if ahead:
        rmax = max(ahead)
        line += (" No rain expected for the rest of the day."
                 if rmax < 20 else
                 f" Rain chance builds to {rmax} percent later.")
    return line


def parse_ics(text: str) -> list[dict]:
    text = text.replace("\r\n ", "").replace("\r\n", "\n")
    events, cur = [], None
    for line in text.split("\n"):
        if line == "BEGIN:VEVENT":
            cur = {}
        elif line == "END:VEVENT" and cur is not None:
            events.append(cur)
            cur = None
        elif cur is not None and ":" in line:
            key, _, value = line.partition(":")
            bare = key.split(";")[0]
            if bare == "EXDATE":
                cur.setdefault("EXDATES", []).append(value.strip())
            cur.setdefault(bare, value.strip())
            if "TZID=" in key:
                cur.setdefault(bare + "_TZ", key.split("TZID=")[1])
    return events


def event_start(ev: dict) -> datetime | None:
    raw = ev.get("DTSTART", "")
    try:
        if raw.endswith("Z"):
            return datetime.strptime(raw, "%Y%m%dT%H%M%SZ").replace(
                tzinfo=ZoneInfo("UTC")).astimezone(ET)
        if "T" in raw:
            tz = ZoneInfo(ev.get("DTSTART_TZ", "America/New_York"))
            return datetime.strptime(raw, "%Y%m%dT%H%M%S").replace(tzinfo=tz).astimezone(ET)
        return datetime.strptime(raw, "%Y%m%d").replace(tzinfo=ET)  # all-day
    except ValueError:
        return None


_WEEKDAYS = {"MO": 0, "TU": 1, "WE": 2, "TH": 3, "FR": 4,
             "SA": 5, "SU": 6}


def _parse_until(v: str) -> date | None:
    try:
        if v.endswith("Z"):
            return datetime.strptime(
                v, "%Y%m%dT%H%M%SZ").replace(
                tzinfo=ZoneInfo("UTC")).astimezone(ET).date()
        if "T" in v:
            return datetime.strptime(v, "%Y%m%dT%H%M%S").date()
        return datetime.strptime(v, "%Y%m%d").date()
    except ValueError:
        return None


def _excluded(ev: dict, day: date) -> bool:
    for raw in ev.get("EXDATES", []):
        for piece in raw.split(","):
            piece = piece.strip()
            try:
                if piece.endswith("Z"):
                    d = datetime.strptime(
                        piece, "%Y%m%dT%H%M%SZ").replace(
                        tzinfo=ZoneInfo("UTC")).astimezone(ET).date()
                elif "T" in piece:
                    d = datetime.strptime(
                        piece, "%Y%m%dT%H%M%S").date()
                else:
                    d = datetime.strptime(piece, "%Y%m%d").date()
            except ValueError:
                continue
            if d == day:
                return True
    return False


def occurrence_on(ev: dict, start: datetime | None,
                  today: date) -> datetime | None:
    """The event's start (ET) if it occurs on `today`.

    One-offs match their DTSTART date. Recurring events are
    expanded from RRULE -- the shapes Google Calendar emits:
    FREQ DAILY/WEEKLY/MONTHLY/YEARLY, INTERVAL, COUNT, UNTIL,
    BYDAY (incl. monthly forms like 1FR / -1FR), BYMONTHDAY,
    plus EXDATE suppression."""
    if start is None:
        return None
    first = start.date()
    if today < first:
        return None
    rule = ev.get("RRULE", "")
    if not rule:
        if first == today and not _excluded(ev, today):
            return start
        return None
    parts = {}
    for kv in rule.split(";"):
        if "=" in kv:
            k, _, v = kv.partition("=")
            parts[k.strip()] = v.strip()
    freq = parts.get("FREQ", "")
    try:
        interval = max(1, int(parts.get("INTERVAL", "1")))
    except ValueError:
        interval = 1
    count = None
    try:
        count = int(parts["COUNT"])
    except (KeyError, ValueError):
        pass
    until = _parse_until(parts["UNTIL"]) if "UNTIL" in parts else None
    if until and today > until:
        return None

    candidates: list[tuple[date, int]] = []
    if freq == "DAILY":
        d, n = first, 1
        while d <= today and n <= 5000:
            candidates.append((d, n))
            d += timedelta(days=interval)
            n += 1
    elif freq == "WEEKLY":
        if parts.get("BYDAY"):
            days = sorted({_WEEKDAYS[x.strip()[-2:]]
                           for x in parts["BYDAY"].split(",")
                           if x.strip()[-2:] in _WEEKDAYS})
        else:
            days = [first.weekday()]
        if not days:
            days = [first.weekday()]
        anchor = first - timedelta(days=first.weekday())
        n = 0
        week = anchor
        while week <= today and n <= 5000:
            for wd in days:
                d = week + timedelta(days=wd)
                if d < first:
                    continue
                n += 1
                candidates.append((d, n))
            week += timedelta(weeks=interval)
    elif freq == "MONTHLY":
        import calendar as _cal
        n = 0
        y, mth = first.year, first.month
        guard = 0
        while (y, mth) <= (today.year, today.month) and guard <= 600:
            guard += 1
            month_days: list[date] = []
            if parts.get("BYMONTHDAY"):
                last = _cal.monthrange(y, mth)[1]
                for tok in parts["BYMONTHDAY"].split(","):
                    try:
                        md = int(tok.strip())
                    except ValueError:
                        continue
                    try:
                        d = (date(y, mth, md) if md > 0
                             else date(y, mth, last + md + 1))
                    except ValueError:
                        continue
                    month_days.append(d)
            elif parts.get("BYDAY"):
                for tok in parts["BYDAY"].split(","):
                    tok = tok.strip()
                    wd = _WEEKDAYS.get(tok[-2:])
                    if wd is None:
                        continue
                    num = tok[:-2]
                    if num == "":
                        d = date(y, mth, 1)
                        while d.weekday() != wd:
                            d += timedelta(days=1)
                        while d.month == mth:
                            month_days.append(d)
                            d += timedelta(days=7)
                        continue
                    try:
                        nth = int(num)
                    except ValueError:
                        continue
                    if nth > 0:
                        d = date(y, mth, 1)
                        while d.weekday() != wd:
                            d += timedelta(days=1)
                        d += timedelta(weeks=nth - 1)
                    else:
                        d = date(y, mth, _cal.monthrange(y, mth)[1])
                        while d.weekday() != wd:
                            d -= timedelta(days=1)
                        d += timedelta(weeks=nth + 1)
                    if d.month == mth:
                        month_days.append(d)
            else:
                try:
                    month_days.append(date(y, mth, first.day))
                except ValueError:
                    pass
            for d in sorted(set(month_days)):
                if d < first:
                    continue
                n += 1
                candidates.append((d, n))
            mth += interval
            y += (mth - 1) // 12
            mth = (mth - 1) % 12 + 1
    elif freq == "YEARLY":
        n = 0
        y = first.year
        while y <= today.year and n <= 500:
            try:
                d = date(y, first.month, first.day)
            except ValueError:
                d = None
            if d is not None and d >= first:
                n += 1
                candidates.append((d, n))
            y += interval
    else:
        return None

    for d, n in candidates:
        if d != today:
            continue
        if count is not None and n > count:
            return None
        if until and d > until:
            return None
        if _excluded(ev, d):
            return None
        return datetime.combine(d, start.timetz())
    return None


def calendar_lines() -> list[str]:
    feeds = [u.strip() for u in os.environ.get("BRINA_CALENDAR_ICS", "").split(",") if u.strip()]
    if not feeds:
        return []
    today = datetime.now(ET).date()
    todays = []
    for url in feeds:
        for ev in parse_ics(fetch_text(url)):
            occ = occurrence_on(ev, event_start(ev), today)
            if occ and ev.get("SUMMARY"):
                todays.append((occ, ev["SUMMARY"], "T" not in ev.get("DTSTART", "")))
    todays.sort(key=lambda x: x[0])
    lines = []
    if not todays:
        lines.append("Your calendar is clear today.")
    else:
        lines.append(f"You have {len(todays)} thing{'s' if len(todays) != 1 else ''} on the calendar today.")
        for start, summary, all_day in todays[:5]:
            if all_day:
                lines.append(f"All day: {summary}.")
            else:
                lines.append(f"At {start.strftime('%I:%M %p').lstrip('0')}: {summary}.")
        if len(todays) > 5:
            lines.append(f"Plus {len(todays) - 5} more.")
    return lines


_WONDERS = ["I genuinely wonder how that one goes.",
            "That could honestly go either way.",
            "Might be worth keeping an eye on.",
            "Should be a fun one to follow."]
_TAILS = ["Should be a good one.", "One to keep an eye on.", ""]
_SIGNOFFS = ["That's the rundown. Have a good one.",
             "That's everything for now. Let's have a day.",
             "That's your brief. Go get it."]


def conversational_fixtures(fixtures: list[dict], seed: int) -> list[str]:
    """Reporter-style fixture talk (his ask, Nov 3, 2026):
    transitions, a spotlight game with a wonder line, human
    framing -- not a data readout. Facts only from the fixture
    list; no standings claims (ESPN's public standings routes
    are dead ends -- probed and parked)."""
    from app.fixtures import MINE, spoken_time
    lines = []
    mine = [f for f in fixtures if f["tier"] == "mine"]
    bigs = [f for f in fixtures if f["tier"] == "big"]
    if mine or bigs:
        lines.append("Let's start with your teams.")
    for i, f in enumerate(mine):
        abbr = "NYK" if f["league"] == "NBA" else "CHE"
        name = MINE[abbr]
        home_game = (abbr == "NYK" and f["home"] == "New York Knicks") or \
                    (abbr == "CHE" and f["home"] == "Chelsea")
        opp = f["away"] if home_game else f["home"]
        where = f"at home against {opp}" if home_game else f"away at {opp}"
        tail = _TAILS[(seed + i) % len(_TAILS)]
        line = (f"Your {name} play today: {where}, "
                f"{spoken_time(f['when'])} Eastern.")
        form = None
        try:
            from app.brief_extras import team_form
            form = team_form(name)
        except Exception:
            form = None
        if form:
            line += f" They're {form}."
        elif tail:
            line += f" {tail}"
        lines.append(line)
    if not mine and bigs:
        lines.append("Quiet day for the Knicks and Chelsea, but "
                     "there's a big one elsewhere.")
    if bigs:
        f = bigs[0]
        label = f" -- {f['label']}, no less" if f["label"] else ""
        lines.append(f"The big game today: {f['away']} at {f['home']}"
                     f"{label}, {spoken_time(f['when'])} Eastern. "
                     f"{_WONDERS[seed % len(_WONDERS)]}")
        for f in bigs[1:3]:
            lines.append(f"Also on: {f['away']} at {f['home']}, "
                         f"{spoken_time(f['when'])} Eastern.")
    if not mine and not bigs:
        lines.append("No Knicks or Chelsea games today, and nothing "
                     "big elsewhere either. Quiet sports day.")
    return lines


def compose() -> str:
    now = datetime.now(ET)
    hour = now.hour
    greet = "Good morning" if hour < 10 else "Good afternoon" if hour < 18 else "Good evening"
    seed = now.day + now.month
    parts = [f"{greet}, Shravan. Here's your {now.strftime('%A, %B ')}"
             f"{now.day}{ordinal(now.day)}."]
    try:
        line = weather_line() if hour < 10 else weather_rest_line()
        if line:
            parts.append(line)
    except Exception as e:
        print(f"[brief] weather failed, skipped: {e}", file=sys.stderr)
    try:
        from app.fixtures import todays_fixtures
        parts.extend(conversational_fixtures(todays_fixtures(), seed))
    except Exception as e:
        print(f"[brief] fixtures failed, skipped: {e}", file=sys.stderr)
    try:
        parts.extend(calendar_lines())
    except Exception as e:
        print(f"[brief] calendar failed, skipped: {e}", file=sys.stderr)
    try:
        from app.brief_extras import (daily_fact, daily_word,
                                      etf_line, tech_headlines)
        heads = tech_headlines()
        if heads:
            parts.append("On the tech side: " + " ".join(heads))
            try:
                from app.personalize import personal_nudge
                nudge = personal_nudge(heads)
                if nudge:
                    parts.append(nudge)
            except Exception:
                pass
        if hour < 10:
            parts.append(daily_word())
            if now.weekday() >= 5:
                parts.append(daily_fact())
            money = etf_line()
            if money:
                parts.append(money)
    except Exception as e:
        print(f"[brief] extras failed, skipped: {e}", file=sys.stderr)
    if hour < 10:
        try:
            from app.brief import day_ahead_lines, payday_line
            pl = payday_line()
            if pl:
                parts.append(pl)
            parts.extend(day_ahead_lines())
        except Exception as e:
            print(f"[brief] day-ahead failed, skipped: {e}", file=sys.stderr)
    else:
        try:
            from app.brief import market_day_line, payday_line
            for _fn in (market_day_line, payday_line):
                _line = _fn()
                if _line:
                    parts.append(_line)
        except Exception as e:
            print(f"[brief] afternoon lines failed, skipped: {e}", file=sys.stderr)
    parts.append(_SIGNOFFS[seed % len(_SIGNOFFS)])
    return "\n\n".join(p for p in parts if p)


def ordinal(n: int) -> str:
    return {1: "st", 2: "nd", 3: "rd"}.get(n % 10 if not 11 <= n % 100 <= 13 else 0, "th")


def main() -> int:
    text = compose()
    print(text)
    if "--sonos" in sys.argv:
        subprocess.run(
            [sys.executable, str(PROJECT / "scripts" / "announce.py"),
             text, "--sonos", "--volume", "35"],
            cwd=str(PROJECT), timeout=300,
        )
    else:
        print("\n(dry run -- add --sonos to hear Isabella read it)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
