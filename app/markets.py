"""Markets for the BRINA screen feed (Nov 6, 2026) -- the
data the Gemini design directions assume: a PORTFOLIO /
Market Watch module. Symbols are HIS actual holdings --
QQQM and VXUS (the $1,500/mo auto-invest split) -- plus SPY
as the market bellwether (the Quant Lab paper system runs
on it). VOO from the design briefs is NOT held; never show
him tickers he doesn't own as "portfolio".

Source: Yahoo Finance's public chart API (no key). One
call per symbol (1-month daily series): last close vs the
prior close = day change %; the last 20 closes ride along
as `spark` points -- the channel draws the sparkline
itself from points. (Stooq's CSV was the first pick; it
returns empty bodies from this network, Yahoo answers.)
Cached 5 minutes; any failure degrades to [] and the
faces hide the module."""
from __future__ import annotations

import json
import time
import urllib.request

_CORE = ["VTI", "VXUS", "FZROX", "FZILX"]
_SYMBOLS = _CORE + ["BTC-USD"]
_DISPLAY = {"BTC-USD": "BTC"}
_cache: dict = {"at": 0.0, "data": []}
_TTL = 300


def _fetch_chart(sym: str) -> dict:
    req = urllib.request.Request(
        f"https://query1.finance.yahoo.com/v8/finance/chart/"
        f"{sym}?range=1mo&interval=1d",
        headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel "
                              "Mac OS X 10_15_7) BRINA/1.0"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.load(r)


def _quote(sym: str, payload: dict) -> dict | None:
    try:
        result = (payload.get("chart") or {}).get("result") or []
        if not result:
            return None
        node = result[0]
        closes = [c for c in ((node.get("indicators") or {})
                              .get("quote") or [{}])[0]
                  .get("close") or [] if c is not None]
        if len(closes) < 2:
            return None
        last, prev = closes[-1], closes[-2]
        price = (node.get("meta") or {}).get(
            "regularMarketPrice") or last
        if not prev:
            return None
        meta = node.get("meta") or {}
        dh = meta.get("regularMarketDayHigh")
        dl = meta.get("regularMarketDayLow")
        return {
            "symbol": sym,
            "price": round(float(price), 2),
            "change_pct": round((last - prev) / prev * 100, 2),
            "change_abs": round(float(last - prev), 2),
            "day_high": round(float(dh), 2) if dh else None,
            "day_low": round(float(dl), 2) if dl else None,
            "spark": [round(float(c), 2) for c in closes[-20:]],
        }
    except Exception:
        return None


def get_markets(force: bool = False) -> list[dict]:
    if (not force and _cache["data"]
            and time.time() - _cache["at"] < _TTL):
        return _cache["data"]
    out = []
    for sym in _SYMBOLS:
        try:
            q = _quote(sym, _fetch_chart(sym))
        except Exception:
            q = None
        if q:
            q["symbol"] = _DISPLAY.get(sym, sym)
            out.append(q)
    if out:
        _cache.update(at=time.time(), data=out)
    return out


def portfolio_spark() -> tuple[list, float]:
    """His holdings as one line: each symbol's closes normalized
    to % change, averaged. Returns (points, change_pct)."""
    sparks = [q["spark"] for q in get_markets()
              if q.get("symbol") in _CORE
              and q.get("spark") and len(q["spark"]) > 1]
    if not sparks:
        return [], 0.0
    n = min(len(sp) for sp in sparks)
    out = []
    for j in range(n):
        vals = [(sp[j] / sp[0] - 1.0) * 100.0 for sp in sparks if sp[0]]
        if vals:
            out.append(round(sum(vals) / len(vals), 3))
    return out, (out[-1] if out else 0.0)


_FUT = [("ES=F", "ES"), ("NQ=F", "NQ"), ("YM=F", "YM"),
        ("^TNX", "TNX"), ("^VIX", "VIX")]
_fut_cache: dict = {"at": 0.0, "data": {}}


def futures() -> dict:
    """Overnight futures + the two gauges a townhouse
    buyer watches: the 10-year yield and the VIX."""
    if _fut_cache["data"] and time.time() - _fut_cache["at"] < _TTL:
        return _fut_cache["data"]
    out = {}
    for sym, key in _FUT:
        try:
            q = _quote(sym, _fetch_chart(sym))
        except Exception:
            q = None
        if q:
            out[key] = q
    if out:
        _fut_cache.update(at=time.time(), data=out)
    return out


_mort_cache: dict = {"at": 0.0, "data": None}
_BENCH_TTL = 300
_bench_cache: dict = {"at": 0.0, "data": None}


def mortgage_rate() -> dict | None:
    """The national 30-year fixed average (FRED MORTGAGE30US,
    weekly, no key needed). The townhouse number."""
    if _mort_cache["data"] and time.time() - _mort_cache["at"] < 21600:
        return _mort_cache["data"]
    try:
        req = urllib.request.Request(
            "https://fred.stlouisfed.org/graph/fredgraph.csv"
            "?id=MORTGAGE30US",
            headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel "
                              "Mac OS X 10_15_7) BRINA/1.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            text = r.read().decode("utf-8", "ignore")
        rows = [ln.split(",") for ln in text.strip().splitlines()[1:]
                if ln.strip()]
        for date_s, val in reversed(rows):
            try:
                rate = float(val)
            except Exception:
                continue
            out = {"rate": rate, "asof": date_s}
            _mort_cache.update(at=time.time(), data=out)
            return out
    except Exception:
        pass
    return _mort_cache["data"]


def benchmark_spark() -> tuple[list, float]:
    """The S&P 500 as the same normalized % line MY MIX
    uses, so the screen can draw him against the market."""
    if _bench_cache["data"] and time.time() - _bench_cache["at"] < _BENCH_TTL:
        return _bench_cache["data"]
    try:
        q = _quote("^GSPC", _fetch_chart("^GSPC"))
    except Exception:
        q = None
    if not q or not q.get("spark") or len(q["spark"]) < 2 or not q["spark"][0]:
        return _bench_cache["data"] or ([], 0.0)
    sp = q["spark"]
    out = [round((c / sp[0] - 1.0) * 100.0, 3) for c in sp]
    res = (out, out[-1] if out else 0.0)
    _bench_cache.update(at=time.time(), data=res)
    return res


_SECTORS = [("XLK", "TECH"), ("XLF", "FIN"), ("XLE", "ENERGY"),
            ("XLV", "HEALTH"), ("XLY", "DISCR"), ("XLP", "STAPLES"),
            ("XLI", "INDUST"), ("XLB", "MATER"), ("XLRE", "ESTATE"),
            ("XLU", "UTIL"), ("XLC", "COMMS")]
_sec_cache: dict = {"at": 0.0, "data": []}


def sectors() -> list[dict]:
    """The 11 S&P sector SPDRs, % on the day -- the
    heatmap strip. Bloomberg energy, Yahoo data."""
    if _sec_cache["data"] and time.time() - _sec_cache["at"] < _TTL:
        return _sec_cache["data"]
    out = []
    for sym, label in _SECTORS:
        try:
            q = _quote(sym, _fetch_chart(sym))
        except Exception:
            q = None
        if q:
            out.append({"sym": label, "change_pct": q["change_pct"]})
    if out:
        _sec_cache.update(at=time.time(), data=out)
    return out


_candle_cache: dict = {"at": 0.0, "data": {}}


def candles(sym: str, points: int = 30) -> list[dict]:
    """Daily OHLC candles for the big-chart face, from
    the same Yahoo chart payload as the closes. Cached
    5 min; degrades to the last good set, then []."""
    now = time.time()
    hit = _candle_cache["data"].get(sym)
    if hit and now - _candle_cache["at"] < _TTL:
        return hit
    out = []
    try:
        payload = _fetch_chart(sym)
        result = (payload.get("chart") or {}).get("result") or []
        node = result[0]
        q = ((node.get("indicators") or {}).get("quote")
             or [{}])[0]
        o = q.get("open") or []
        h = q.get("high") or []
        l = q.get("low") or []
        c = q.get("close") or []
        n = min(len(o), len(h), len(l), len(c))
        for i in range(n):
            if None in (o[i], h[i], l[i], c[i]):
                continue
            out.append({"o": round(float(o[i]), 2),
                        "h": round(float(h[i]), 2),
                        "l": round(float(l[i]), 2),
                        "c": round(float(c[i]), 2)})
        out = out[-points:]
    except Exception:
        out = []
    if not out and hit:
        return hit
    if out:
        _candle_cache["data"][sym] = out
        _candle_cache["at"] = now
    return out
