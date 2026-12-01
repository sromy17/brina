"""The money picture for the MONEY face, from
money_stats.json (gitignored, CFO-fed).

Net worth = Capital One net (Plaid, refreshed by Remy)
+ the Fidelity sleeve computed LIVE from his share
counts x the watchlist prices (the watchlist IS his
holdings: VTI/VXUS brokerage, FZROX/FZILX Roth) + the
401(k) as a static figure (PAS funds have no tickers).
Stored points are dated checkpoints for the slope; the
current value is always the live computation, with the
last reported Fidelity total as the offline fallback."""
import json
import pathlib

_PATH = pathlib.Path(__file__).resolve().parent.parent / "money_stats.json"


def _raw() -> dict:
    try:
        return json.loads(_PATH.read_text())
    except Exception:
        return {}


def _fidelity_live(raw: dict) -> float:
    holdings = raw.get("holdings") or {}
    if not holdings:
        return float(raw.get("fidelity_static") or 0)
    try:
        from .markets import get_markets
        prices = {q["symbol"]: float(q["price"])
                  for q in get_markets()}
    except Exception:
        prices = {}
    total, complete = 0.0, True
    for sym, shares in holdings.items():
        if sym == "SPAXX":
            total += float(shares) * 1.0
        elif sym in prices:
            total += float(shares) * prices[sym]
        else:
            complete = False
    if not complete:
        return float(raw.get("fidelity_static") or total)
    return total


def snapshot() -> dict:
    raw = _raw()
    static = raw.get("static") or {}
    base = sum(float(v) for v in static.values())
    live = base + _fidelity_live(raw)
    pts = [p for p in raw.get("points", [])
           if isinstance(p, dict) and "value" in p]
    vals = [float(p["value"]) for p in pts]
    if not vals:
        vals = [live]
    spark = vals + [live]
    chg = ((live - vals[0]) / vals[0] * 100.0) if vals[0] else 0.0
    house = raw.get("house") or {}
    saved = float(house.get("saved") or 0)
    target = float(house.get("target") or 0)
    return {
        "points": spark,
        "value": round(live, 2),
        "change_pct": round(chg, 2),
        "house": {"saved": saved, "target": target,
                  "pct": round(saved / target * 100.0, 1) if target else 0.0},
    }
