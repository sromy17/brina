"""GitHub activity parser (Dec 1, 2026): PushEvents become
the morning screen's RECENT CHANGES lines; everything else
is ignored; offline degrades quietly."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.github_activity import parse_events

EVENTS = [
    {"type": "CreateEvent", "repo": {"name": "sromy17/brina"},
     "payload": {}, "created_at": "2026-12-01T17:23:00Z"},
    {"type": "PushEvent", "repo": {"name": "sromy17/brina"},
     "created_at": "2026-12-01T17:31:00Z",
     "payload": {"commits": [
         {"message": "Modern graphite redesign\n\nlong body"},
         {"message": "Morning auto-assembly"}]}},
    {"type": "PushEvent", "repo": {"name": "sromy17/quant-lab"},
     "created_at": "2026-12-01T17:32:00Z",
     "payload": {"commits": [{"message": "Paper journal: flip cycle"}]}},
    {"type": "WatchEvent", "repo": {"name": "x/y"}, "payload": {}},
]

def test_repo_commits():
    from app.github_activity import parse_repo_commits
    out = parse_repo_commits("brina", [
        {"commit": {"message": "Ship it\n\nbody", "author": {"date": "2026-12-01T17:31:00Z"}}},
        {"commit": {"message": "WIP", "author": {"date": "2026-12-01T17:30:00Z"}}}])
    assert out[0] == {"repo": "brina", "message": "Ship it", "when": "2026-12-01T17:31:00Z"}
    assert parse_repo_commits("x", None) == []


if __name__ == "__main__":
    out = parse_events(EVENTS)
    assert [o["message"] for o in out] == [
        "Modern graphite redesign", "Morning auto-assembly",
        "Paper journal: flip cycle"], out
    assert out[0]["repo"] == "brina" and out[0]["when"].endswith("Z")
    assert parse_events(None) == [] and parse_events([]) == []
    assert len(parse_events(EVENTS, limit=2)) == 2
    test_repo_commits()
    print("test_github_activity: PASS")

