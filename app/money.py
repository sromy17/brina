"""The money picture for the MONEY face, from
money_stats.json (gitignored, CFO-fed): net-worth
checkpoints + the house fund. v1 scope: Capital One
liquid via Plaid (HYSA + checking - card). Fidelity
checkpoints get appended as totals are known."""
import json
import pathlib

_PATH = pathlib.Path(__file__).resolve().parent.parent / "money_stats.json"


def snapshot() -> dict:
    try:
        raw = json.loads(_PATH.read_text())
    except Exception:
        raw = {}
    pts = [p for p in raw.get("points", [])
           if isinstance(p, dict) and "value" in p]
    vals = [float(p["value"]) for p in pts]
    value = vals[-1] if vals else 0.0
    chg = ((vals[-1] - vals[0]) / vals[0] * 100.0
           if len(vals) > 1 and vals[0] else 0.0)
    spark = vals if len(vals) > 1 else ([vals[0], vals[0]] if vals else [])
    house = raw.get("house") or {}
    saved = float(house.get("saved") or 0)
    target = float(house.get("target") or 0)
    return {
        "points": spark,
        "value": value,
        "change_pct": round(chg, 2),
        "house": {"saved": saved, "target": target,
                  "pct": round(saved / target * 100.0, 1) if target else 0.0},
    }
