"""Morning payload tests: section assembly, the calendar ->
fallback bridge, and config-driven workouts. Sources are
stubbed at their home modules (morning.py imports lazily)."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app.brief as brief
import app.brief_extras as extras
import app.markets as markets
import app.morning as morning
import app.news as news
import app.screen_data as screen_data


def stub_all(calendar):
    brief.weather = lambda: {"temp": 61, "sky": "clear", "high": 70,
                             "low": 48, "rain_pct": 10}
    brief.calendar_lines = lambda: calendar
    markets.get_markets = lambda force=False: [
        {"symbol": "QQQM", "price": 285.1, "change_pct": 0.4, "spark": [1, 2, 3]}]
    screen_data._scores = lambda: [
        {"league": "NBA", "home": "New York Knicks", "away": "Boston Celtics",
         "home_score": "", "away_score": "", "state": "pre", "detail": "",
         "clock": "", "time": "7:30 PM", "mine": True, "label": ""}]
    news.get_news = lambda: {"Knicks": [{"headline": "Knicks roll", "link": "http://x"}]}
    extras.tech_headlines_rich = lambda n=5: [{"title": "T", "url": "http://y"}]


def with_config(cfg):
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    json.dump(cfg, f)
    f.close()
    morning._CONFIG = Path(f.name)


def main():
    # 1) Live calendar wins; times parse out of the lines.
    stub_all(["9:00 AM — Team standup", "1:30 PM — 1:1 with Anirban"])
    with_config({"workouts": [{"name": "Quad sets", "detail": "2 x 10"}],
                 "meetings_fallback": [{"time": "8:00 AM", "title": "SHOULD NOT APPEAR"}]})
    d = morning.build_morning()
    assert d["meetings_source"] == "calendar", d["meetings_source"]
    assert d["meetings"][0] == {"time": "9:00 AM", "title": "Team standup"}, d["meetings"]
    assert d["workouts"][0]["name"] == "Quad sets"
    assert d["weather"]["temp"] == 61 and d["markets"][0]["symbol"] == "QQQM"
    assert d["sports"]["scores"][0]["mine"] is True
    assert d["sports"]["headlines"][0]["headline"] == "Knicks roll"
    assert d["tech"][0]["title"] == "T" and d["greeting"]

    # 2) Empty calendar -> the hard-coded bridge engages, labeled.
    stub_all([])
    with_config({"workouts": [], "meetings_fallback":
                 [{"time": "7:45 AM", "title": "PT check-in"}]})
    d = morning.build_morning()
    assert d["meetings_source"] == "fallback", d["meetings_source"]
    assert d["meetings"] == [{"time": "7:45 AM", "title": "PT check-in"}]

    # 3) Empty calendar + no fallback -> honest "none".
    with_config({"workouts": [], "meetings_fallback": []})
    d = morning.build_morning()
    assert d["meetings_source"] == "none" and d["meetings"] == []

    print("MORNING PAYLOAD PASS: calendar/fallback/none + all sections")


if __name__ == "__main__":
    main()

# markets rows carry the richer fields the tile renders
from app.markets import _quote as _q
_payload = {"chart": {"result": [{
    "meta": {"regularMarketPrice": 101.0,
             "regularMarketDayHigh": 102.5,
             "regularMarketDayLow": 99.5},
    "indicators": {"quote": [{"close": [98.0, 100.0, 101.0]}]}}]}}
_row = _q("VTI", _payload)
assert _row and _row["change_abs"] == 1.0 and _row["day_high"] == 102.5, _row
print("MARKETS RICH ROWS PASS")
