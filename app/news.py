"""Team headlines for the dashboard -- Knicks + Chelsea via
ESPN's public news API (the ?team= shape; the /teams/{id}/news
shape returns empty). Cached 10 minutes, per-team graceful:
one feed failing never blanks the other."""
from __future__ import annotations

import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

FEEDS = {
    "Knicks": ("https://site.api.espn.com/apis/site/v2/sports/"
               "basketball/nba/news?team=ny&limit=4"),
    "Chelsea": ("https://site.api.espn.com/apis/site/v2/sports/"
                "soccer/eng.1/news?team=363&limit=4"),
}
_cache: dict = {"at": 0.0, "data": {}}


def _fetch(url: str) -> list[dict]:
    req = urllib.request.Request(url, headers={"User-Agent": "BRINA/1.0"})
    with urllib.request.urlopen(req, timeout=8) as r:
        data = json.load(r)
    out = []
    for a in data.get("articles", [])[:4]:
        img = ""
        for im in a.get("images") or []:
            img = im.get("url") or im.get("href") or ""
            if img:
                break
        out.append({
            "headline": a.get("headline") or "",
            "description": (a.get("description") or "")[:180],
            "published": a.get("published") or "",
            "link": ((a.get("links") or {}).get("web") or {}).get("href") or "",
            "image": img,
        })
    return out


def get_news() -> dict:
    if time.time() - _cache["at"] < 600 and _cache["data"]:
        return _cache["data"]
    data: dict = {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {name: pool.submit(_fetch, url)
                   for name, url in FEEDS.items()}
        for name, fut in futures.items():
            try:
                data[name] = fut.result()
            except Exception:
                data[name] = []
    _cache.update(at=time.time(), data=data)
    return data
