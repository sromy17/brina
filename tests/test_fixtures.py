"""Offline tests for the fixtures engine (canned ESPN-shaped data)."""
from app.fixtures import ELITE_NBA, ELITE_SOCCER, brief_lines, parse_events


def ev(eid, date, home_abbr, home_name, away_abbr, away_name):
    return {
        "id": eid, "date": date, "status": {"type": {"state": "pre"}},
        "competitions": [{"competitors": [
            {"homeAway": "home", "team": {"abbreviation": home_abbr, "displayName": home_name}},
            {"homeAway": "away", "team": {"abbreviation": away_abbr, "displayName": away_name}},
        ]}],
    }


def test_big_match_needs_both_elite():
    data = {"events": [
        ev("1", "2026-11-03T20:00Z", "ATM", "Atlético Madrid", "BAY", "Bayern Munich"),
        ev("2", "2026-11-03T20:00Z", "LIV", "Liverpool", "FUL", "Fulham"),  # one elite only
    ]}
    out = parse_events(data, "Champions League", ELITE_SOCCER)
    assert [f["id"] for f in out] == ["1"]
    assert out[0]["tier"] == "big"


def test_my_teams_always_count():
    data = {"events": [
        ev("3", "2026-11-04T00:30Z", "NY", "New York Knicks", "MIA", "Miami Heat"),
    ]}
    out = parse_events(data, "NBA", ELITE_NBA)
    assert out[0]["tier"] == "mine"


def test_regression_the_real_nov_4_knicks_game():
    """The game BRINA missed (Nov 4, 2026): Knicks-Bulls at the
    Garden, shaped exactly as ESPN's API sent it -- home team
    abbreviated "NY", not "NYK"."""
    data = {"events": [
        ev("401810241", "2026-11-05T00:30Z", "NY", "New York Knicks",
           "CHI", "Chicago Bulls"),
    ]}
    out = parse_events(data, "NBA", ELITE_NBA)
    assert len(out) == 1 and out[0]["tier"] == "mine"
    lines = brief_lines(out)
    assert any("Knicks play today: against Chicago Bulls" in line
               for line in lines)


def test_el_clasico_gets_its_name():
    data = {"events": [
        ev("4", "2026-11-03T20:00Z", "RMA", "Real Madrid", "BAR", "Barcelona"),
    ]}
    out = parse_events(data, "La Liga", ELITE_SOCCER)
    assert out[0]["label"] == "El Clásico"


def test_brief_collapses_big_matches_to_one_line():
    fixtures = parse_events({"events": [
        ev("1", "2026-11-03T20:00Z", "ATM", "Atlético Madrid", "BAY", "Bayern Munich"),
        ev("5", "2026-11-03T22:00Z", "ARS", "Arsenal", "MCI", "Manchester City"),
    ]}, "Champions League", ELITE_SOCCER)
    lines = brief_lines(fixtures)
    assert len(lines) == 1 and lines[0].startswith("Big games today:")
