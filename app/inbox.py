"""Life digest for the morning face: packages arriving,
alerts, coming-up items.

v1 source: inbox_digest.json in the project root
(hand-fed, gitignored -- never committed). Items:
{"kind": "arriving|alert|coming_up", "date": "YYYY-MM-DD",
 "text": "one short line"}. Sorted by date, soonest first.
A Gmail/IMAP poller can write the same file later; the
face and payload do not care where the file came from.
"""
import json
import pathlib

_PATH = pathlib.Path(__file__).resolve().parent.parent / "inbox_digest.json"


def digest(limit: int = 6) -> list[dict]:
    try:
        raw = json.loads(_PATH.read_text())
        items = raw.get("items", []) if isinstance(raw, dict) else []
    except Exception:
        return []
    items = [i for i in items if isinstance(i, dict) and i.get("text")]
    items.sort(key=lambda i: i.get("date", "9999-99-99"))
    return items[:limit]
