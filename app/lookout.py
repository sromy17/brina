"""The lookout: things BRINA watches for him -- townhouse
listings first. Source: lookout.json in the project root
(gitignored, hand/assistant-fed v1). Items: {"text": ...}.
A scraper can write the same file later; the payload
does not care where the file came from."""
import json
import pathlib

_PATH = pathlib.Path(__file__).resolve().parent.parent / "lookout.json"


def items(limit: int = 3) -> list[dict]:
    try:
        raw = json.loads(_PATH.read_text())
        rows = raw.get("items", []) if isinstance(raw, dict) else []
    except Exception:
        return []
    out = [{"kind": "lookout", "text": r["text"]}
           for r in rows if isinstance(r, dict) and r.get("text")]
    return out[:limit]
