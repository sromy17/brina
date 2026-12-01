"""Recent GitHub activity for the morning screen (Dec 1, 2026).

His ask: a "recent changes" strip on the homepage -- what
shipped lately, next to the workouts, weather, stocks,
sports and tech. Source: the public events feed for his
GitHub (sromy17; repos are public, no token needed).
Cached 10 minutes; degrades to the last good pull, then
to empty -- the morning screen never waits on GitHub.
"""
from __future__ import annotations

import json
import os
import time
import urllib.request

USER = os.environ.get("BRINA_GITHUB_USER", "sromy17")
_CACHE: dict = {"at": 0.0, "items": []}


def parse_events(events, limit: int = 5) -> list[dict]:
    out: list[dict] = []
    for ev in events or []:
        if not isinstance(ev, dict) or ev.get("type") != "PushEvent":
            continue
        repo = ((ev.get("repo") or {}).get("name") or "").split("/")[-1]
        for c in (ev.get("payload") or {}).get("commits") or []:
            msg = (c.get("message") or "").split("\n")[0].strip()
            if msg:
                out.append({"repo": repo, "message": msg,
                            "when": ev.get("created_at", "")})
            if len(out) >= limit:
                return out
    return out


def parse_repo_commits(repo: str, commits, limit: int = 5) -> list[dict]:
    out: list[dict] = []
    for c in commits or []:
        commit = (c or {}).get("commit") or {}
        msg = (commit.get("message") or "").split("\n")[0].strip()
        when = ((commit.get("author") or {}).get("date") or "")
        if msg:
            out.append({"repo": repo, "message": msg, "when": when})
        if len(out) >= limit:
            break
    return out


def _get(path: str):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        headers={"User-Agent": "BRINA-morning",
                 "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=6) as resp:
        return json.loads(resp.read().decode())


def _fetch(limit: int) -> list[dict]:
    # Primary: his most recently pushed repos -> their latest
    # commits (deterministic; the events feed lags and can
    # sit empty). Fallback: the public events feed.
    try:
        repos = _get(f"/users/{USER}/repos?sort=pushed&direction=desc&per_page=5")
        items: list[dict] = []
        for r in repos or []:
            name = (r or {}).get("name") or ""
            if not name:
                continue
            try:
                items += parse_repo_commits(
                    name, _get(f"/repos/{USER}/{name}/commits?per_page=30"), 30)
            except Exception:
                continue
        items.sort(key=lambda x: x["when"], reverse=True)
        if items:
            return items
    except Exception:
        pass
    return parse_events(_get(f"/users/{USER}/events/public?per_page=30"), limit)


def recent_commits(limit: int = 5) -> list[dict]:
    now = time.time()
    if now - _CACHE["at"] < 600 and _CACHE["items"]:
        return _CACHE["items"][:limit]
    try:
        items = _fetch(limit)
        _CACHE.update(at=now, items=items)
        return items[:limit]
    except Exception:
        return _CACHE["items"][:limit]


def activity_days(days: int = 14) -> list[int]:
    """Commits per day for the last `days` days (oldest first),
    bucketed in his timezone -- the GitHub tile's activity
    blocks. Degrades to [] offline."""
    from datetime import date, datetime
    from zoneinfo import ZoneInfo
    try:
        items = recent_commits(1000)
    except Exception:
        return []
    if not items:
        return []
    et = ZoneInfo("America/New_York")
    today = datetime.now(et).date()
    counts = [0] * days
    for it in items:
        when = (it or {}).get("when") or ""
        try:
            d = datetime.fromisoformat(
                when.replace("Z", "+00:00")).astimezone(et).date()
        except Exception:
            continue
        delta = (today - d).days
        if 0 <= delta < days:
            counts[days - 1 - delta] += 1
    return counts
