"""Match fixtures for the Morning Brief and the match-alert watcher.

Shravan's tiers (Nov 3, 2026):
  - "mine": Knicks and Chelsea. ALWAYS announced, any opponent.
  - "big": elite vs elite only. Soccer pool (Champions League
    class): Liverpool, Man United, Man City, Chelsea, Barcelona,
    Real Madrid, Inter, Bayern, Arsenal, PSG, Dortmund, Atletico,
    Juventus, Milan, Napoli, Spurs. NBA pool: Celtics, Thunder,
    Lakers, Nuggets, Warriors (plus the Knicks, already tier 1).
    A big match needs BOTH sides in the pool -- elite teams
    beating up small teams is not news.

Sources: ESPN's public scoreboards (no key). Leagues scanned:
Premier League, Champions League, La Liga, Serie A, Bundesliga,
NBA. Matching is by team abbreviation (stable across ESPN's
display-name variations).
"""
from __future__ import annotations

import json
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")

SOCCER_LEAGUES = {
    "eng.1": "Premier League",
    "uefa.champions": "Champions League",
    "esp.1": "La Liga",
    "ita.1": "Serie A",
    "ger.1": "Bundesliga",
}
NBA_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"

ELITE_SOCCER = {
    "LIV", "MUN", "MCI", "CHE", "BAR", "RMA", "INT", "BAY", "ARS",
    "PSG", "DOR", "ATM", "JUV", "MIL", "NAP", "TOT",
}
# ESPN's REAL NBA abbreviations, verified against the live API
# (Nov 5, 2026): the Knicks are "NY", the Warriors "GS". The
# original table used "NYK"/"GSW", which ESPN never sends --
# so every Knicks game was silently invisible and the brief
# said "no games" on game days (Nov 4: Knicks-Bulls, missed).
ELITE_NBA = {"BOS", "OKC", "LAL", "DEN", "GS", "NY"}
MINE = {"NY": "The Knicks", "CHE": "Chelsea"}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "BRINA/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


def classify(abbr_home: str, abbr_away: str, elite: set[str]) -> str | None:
    if abbr_home in MINE or abbr_away in MINE:
        return "mine"
    if abbr_home in elite and abbr_away in elite:
        return "big"
    return None


def parse_events(data: dict, league_label: str, elite: set[str]) -> list[dict]:
    out = []
    for ev in data.get("events", []):
        comp = (ev.get("competitions") or [{}])[0]
        teams = comp.get("competitors", [])
        if len(teams) < 2:
            continue
        home = next((t for t in teams if t.get("homeAway") == "home"), teams[0])
        away = next((t for t in teams if t.get("homeAway") == "away"), teams[1])
        tier = classify(home["team"].get("abbreviation", ""),
                        away["team"].get("abbreviation", ""), elite)
        if not tier:
            continue
        when = datetime.fromisoformat(ev["date"].replace("Z", "+00:00")).astimezone(ET)
        label = ""
        pair = {home["team"].get("abbreviation"), away["team"].get("abbreviation")}
        if pair == {"BAR", "RMA"}:
            label = "El Clásico"
        out.append({
            "id": str(ev.get("id", "")),
            "league": league_label,
            "home": home["team"]["displayName"],
            "away": away["team"]["displayName"],
            "when": when,
            "tier": tier,
            "label": label,
            "state": ((ev.get("status") or {}).get("type") or {}).get("state", ""),
        })
    return sorted(out, key=lambda f: f["when"])


def parse_scores(data: dict, league_label: str, elite: set[str]) -> list[dict]:
    """Like parse_events, but with scores + status detail for
    the Ambient Console hero card (Nov 4, 2026)."""
    out = []
    for ev in data.get("events", []):
        comp = (ev.get("competitions") or [{}])[0]
        teams = comp.get("competitors", [])
        if len(teams) < 2:
            continue
        home = next((t for t in teams if t.get("homeAway") == "home"), teams[0])
        away = next((t for t in teams if t.get("homeAway") == "away"), teams[1])
        tier = classify(home["team"].get("abbreviation", ""),
                        away["team"].get("abbreviation", ""), elite)
        if not tier:
            continue
        when = datetime.fromisoformat(ev["date"].replace("Z", "+00:00")).astimezone(ET)
        st = (ev.get("status") or {})
        pair = {home["team"].get("abbreviation"), away["team"].get("abbreviation")}
        out.append({
            "league": league_label,
            "home": home["team"]["displayName"],
            "away": away["team"]["displayName"],
            "home_score": home.get("score") or "",
            "away_score": away.get("score") or "",
            "when": when.isoformat(),
            "time_label": spoken_time(when),
            "state": ((st.get("type") or {}).get("state") or ""),
            "detail": ((st.get("type") or {}).get("detail") or ""),
            "clock": st.get("displayClock") or "",
            "tier": tier,
            "label": "El Clásico" if pair == {"BAR", "RMA"} else "",
            "mine": tier == "mine",
        })
    return sorted(out, key=lambda f: f["when"])


def todays_scores() -> list[dict]:
    today = datetime.now(ET).strftime("%Y%m%d")

    def _soccer(slug_label):
        slug, label = slug_label
        url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/scoreboard?dates={today}"
        try:
            return parse_scores(fetch_json(url), label, ELITE_SOCCER)
        except Exception:
            return []

    def _nba():
        try:
            return parse_scores(fetch_json(f"{NBA_URL}?dates={today}"), "NBA", ELITE_NBA)
        except Exception:
            return []

    from concurrent.futures import ThreadPoolExecutor
    out: list[dict] = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        for part in pool.map(_soccer, SOCCER_LEAGUES.items()):
            out.extend(part)
        out.extend(pool.submit(_nba).result())
    return sorted(out, key=lambda f: f["when"])


def todays_fixtures() -> list[dict]:
    """All tier-1 and big fixtures for today (Eastern). Per-league
    failures are skipped, never fatal."""
    today = datetime.now(ET).strftime("%Y%m%d")

    def _soccer(slug_label):
        slug, label = slug_label
        url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/scoreboard?dates={today}"
        try:
            return parse_events(fetch_json(url), label, ELITE_SOCCER)
        except Exception:
            return []

    def _nba():
        try:
            return parse_events(fetch_json(f"{NBA_URL}?dates={today}"), "NBA", ELITE_NBA)
        except Exception:
            return []

    from concurrent.futures import ThreadPoolExecutor
    fixtures: list[dict] = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        for part in pool.map(_soccer, SOCCER_LEAGUES.items()):
            fixtures.extend(part)
        fixtures.extend(pool.submit(_nba).result())
    return sorted(fixtures, key=lambda f: f["when"])


def spoken_time(when: datetime) -> str:
    return when.strftime("%I:%M %p").lstrip("0")


def brief_lines(fixtures: list[dict]) -> list[str]:
    """Morning-brief wording: his teams get their own lines; big
    matches collapse into ONE compact line so the brief stays
    light (his format call, Nov 3, 2026)."""
    lines = []
    for f in fixtures:
        if f["tier"] == "mine":
            mine_abbr = "NY" if f["league"] == "NBA" else "CHE"
            name = MINE[mine_abbr]
            home_game = (mine_abbr == "NY" and f["home"] == "New York Knicks") or \
                        (mine_abbr == "CHE" and f["home"] == "Chelsea")
            opp = f["away"] if home_game else f["home"]
            where = "at home" if home_game else f"away at {opp}"
            versus = f"against {opp}" if home_game else where
            lines.append(f"{name} play today: {versus}, {spoken_time(f['when'])} Eastern.")
    bigs = [f for f in fixtures if f["tier"] == "big"]
    if bigs:
        bits = []
        for f in bigs[:3]:
            bit = f"{f['away']} at {f['home']}"
            if f["label"]:
                bit += f" ({f['label']})"
            bits.append(f"{bit}, {spoken_time(f['when'])}")
        lines.append("Big games today: " + "; ".join(bits) + ".")
    if not lines:
        lines.append("No Knicks or Chelsea games today.")
    return lines
