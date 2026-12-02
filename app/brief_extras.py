"""Brief extras -- the conversational layer of the morning brief.

Two feeds, both free and keyless, each cached and each allowed
to fail quietly (the brief never breaks over a bonus section):

  - Tech headlines: Hacker News top stories, filtered to the
    AI / big-tech world a Fidelity engineer should clock.
  - His ETFs: QQQM + VXUS day moves from Nasdaq's public quote
    API -- spoken like a person ("down a bit under a percent"),
    never a data dump. Information only; BRINA doesn't trade.
"""
from __future__ import annotations

import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

_cache: dict = {"tech": (0.0, []), "etf": (0.0, None), "form": {}}

TECH_KEYS = ("ai", "openai", "anthropic", "gpt", "llm", "model",
             "google", "apple", "microsoft", "nvidia", "meta",
             "amazon", "chip", "semiconductor", "robot", "tesla",
             "spacex", "quantum", "startup", "software", "data")


def _get_json(url: str, ua: str = "BRINA/1.0") -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.load(r)


def tech_headlines(limit: int = 2) -> list[str]:
    at, cached = _cache["tech"]
    if time.time() - at < 1800 and cached:
        return cached
    try:
        ids = _get_json(
            "https://hacker-news.firebaseio.com/v0/topstories.json")[:36]
        with ThreadPoolExecutor(max_workers=8) as pool:
            items = list(pool.map(
                lambda i: _get_json(
                    f"https://hacker-news.firebaseio.com/v0/item/{i}.json"),
                ids))
        import re as _re
        out = []
        for it in items:
            title = (it or {}).get("title") or ""
            words = set(_re.findall(r"[a-z0-9]+", title.lower()))
            if title and words & set(TECH_KEYS):
                out.append(title.rstrip(".") + ".")
            if len(out) >= limit:
                break
    except Exception:
        out = []
    _cache["tech"] = (time.time(), out)
    return out


def etf_line() -> str | None:
    at, cached = _cache["etf"]
    if time.time() - at < 3600 and cached:
        return cached
    ua = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
          "AppleWebKit/537.36")

    def one(sym: str) -> str | None:
        try:
            d = _get_json(
                f"https://api.nasdaq.com/api/quote/{sym}/info?assetclass=etf",
                ua)
            p = (d.get("data") or {}).get("primaryData") or {}
            pct = float((p.get("percentageChange") or "0").strip("%+,"))
            price = float((p.get("lastSalePrice") or "$0").strip("$").replace(",", ""))
            move = "up" if pct > 0 else "down" if pct < 0 else "flat"
            mag = (f"about {abs(pct):.1f} percent" if abs(pct) >= 0.15
                   else "just a hair")
            return (f"{sym} is {move} {mag} at the latest check, "
                    f"around ${price:,.0f}")
        except Exception:
            return None

    parts = [p for p in (one("QQQM"), one("VXUS")) if p]
    line = ("Quick money check: " + "; ".join(parts) + ".") if parts else None
    _cache["etf"] = (time.time(), line)
    return line


def etf_quotes() -> list[dict]:
    """Structured QQQM/VXUS quotes for the Ambient Console
    (the spoken brief uses etf_line's prose instead)."""
    ua = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
          "AppleWebKit/537.36")

    def one(sym: str):
        try:
            d = _get_json(
                f"https://api.nasdaq.com/api/quote/{sym}/info?assetclass=etf",
                ua)
            p = (d.get("data") or {}).get("primaryData") or {}
            return {"symbol": sym,
                    "price": float((p.get("lastSalePrice") or "$0").strip("$").replace(",", "")),
                    "pct": float((p.get("percentageChange") or "0").strip("%+,"))}
        except Exception:
            return None

    return [q for q in (one("QQQM"), one("VXUS")) if q]


_IMG_CACHE: dict = {}


def _og_meta(url: str) -> tuple:
    """A story page's og:image + og:description. The image
    feeds the TECH NEWS tile; the description feeds the
    spoken deep-dive and Ask BRINA's context, so 'tell me
    more about that story' has something to answer from."""
    import re as _re
    if url in _IMG_CACHE:
        return _IMG_CACHE[url]
    img, desc = "", ""
    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "Mozilla/5.0 BRINA/1.0"})
        with urllib.request.urlopen(req, timeout=6) as r:
            html = r.read(65536).decode("utf-8", "ignore")
        m = (_re.search(r'property=["\']og:image["\']\s+content=["\']([^"\']+)', html)
             or _re.search(r'content=["\']([^"\']+)["\']\s+property=["\']og:image', html))
        if m:
            img = m.group(1)
        m = (_re.search(r'property=["\']og:description["\']\s+content=["\']([^"\']+)', html)
             or _re.search(r'content=["\']([^"\']+)["\']\s+property=["\']og:description', html))
        if m:
            desc = m.group(1).strip()
    except Exception:
        img, desc = "", ""
    if len(_IMG_CACHE) > 200:
        _IMG_CACHE.clear()
    _IMG_CACHE[url] = (img, desc)
    return img, desc


def _og_image(url: str) -> str:
    return _og_meta(url)[0]


def tech_headlines_rich(limit: int = 5) -> list[dict]:
    """Tech headlines WITH links -- the console is display-only
    but articles stay clickable (his call, Nov 4, 2026)."""
    try:
        ids = _get_json(
            "https://hacker-news.firebaseio.com/v0/topstories.json")[:36]
        with ThreadPoolExecutor(max_workers=8) as pool:
            items = list(pool.map(
                lambda i: _get_json(
                    f"https://hacker-news.firebaseio.com/v0/item/{i}.json"),
                ids))
        import re as _re
        out = []
        for it in items:
            title = (it or {}).get("title") or ""
            words = set(_re.findall(r"[a-z0-9]+", title.lower()))
            if title and words & set(TECH_KEYS):
                out.append({"title": title.rstrip("."),
                            "url": it.get("url") or
                            f"https://news.ycombinator.com/item?id={it.get('id')}"})
            if len(out) >= limit:
                break
        if out:
            with ThreadPoolExecutor(max_workers=5) as pool:
                metas = list(pool.map(
                    _og_meta, [o["url"] for o in out]))
            for o, (img, desc) in zip(out, metas):
                o["image"] = img
                o["desc"] = desc
        return out
    except Exception:
        return []


# --- Daily word + fun fact (his ask, Nov 3, 2026) -----------
# He admires people who talk super clearly and wants to build
# his own speech: one tech term a day, defined plainly, with a
# sentence he can actually use at work. Facts on weekends.
WORD_BANK = [
    ("latency", "how long one single request takes, start to finish",
     "The API's latency doubled right after the deploy."),
    ("throughput", "how much work a system finishes per unit of time",
     "We raised throughput by batching the writes."),
    ("idempotent", "safe to run twice -- the second run changes nothing new",
     "Retries are fine because the endpoint is idempotent."),
    ("race condition", "a bug where the outcome depends on who finishes first",
     "The flaky test was a race condition, not bad data."),
    ("backpressure", "slowing the sender down when the receiver can't keep up",
     "The queue gives us backpressure instead of dropped requests."),
    ("eventual consistency", "systems agree on the data, just not instantly",
     "The dashboard lags a few seconds -- that's eventual consistency."),
    ("cache invalidation", "knowing when a stored copy has gone stale",
     "Half the bug was cache invalidation, as always."),
    ("sharding", "splitting one big dataset across many machines by a key",
     "We shard users by region to keep queries fast."),
    ("load balancer", "the traffic cop that spreads requests across servers",
     "The load balancer routes around a sick instance automatically."),
    ("webhook", "an HTTP callback that fires when something happens",
     "Stripe sends a webhook when a payment clears."),
    ("feature flag", "a switch that turns behavior on or off without deploying",
     "We shipped it dark behind a feature flag."),
    ("technical debt", "shortcuts that charge interest until you clean them up",
     "Skipping tests was technical debt, and it came due."),
    ("observability", "understanding a system from its logs, metrics, and traces",
     "Good observability turned a mystery outage into a ten-minute fix."),
    ("concurrency", "juggling many tasks at once -- not the same as doing them simultaneously",
     "The service handles concurrency with a worker pool."),
    ("parallelism", "actually doing several things at the same instant, on separate cores",
     "Parallelism is what the extra cores buy you."),
    ("serialization", "turning an object into bytes so it can travel or be stored",
     "Serialization bugs hide in the date fields."),
    ("regression", "something that used to work and broke again",
     "The update introduced a regression in the login flow."),
    ("refactoring", "improving the structure of code without changing what it does",
     "Friday was refactoring -- same behavior, cleaner code."),
    ("dead letter queue", "where failed messages land so someone can inspect them",
     "Poison messages end up in the dead letter queue, not the void."),
    ("API gateway", "the single front door that routes to many backend services",
     "Auth happens once, at the API gateway."),
    ("container", "an app packaged with everything it needs, isolated from the host",
     "The container runs the same on my laptop and in prod."),
    ("orchestration", "software coordinating many moving parts automatically",
     "Kubernetes is orchestration for containers."),
    ("memoization", "caching a function's answers so repeat calls are free",
     "Memoization turned an exponential mess into a blink."),
    ("Big O", "how an algorithm's cost grows as the input grows",
     "Nested loops over the same list -- that's O of n squared trouble."),
    ("OAuth", "logging in through another service without sharing your password",
     "Sign in with Google is OAuth under the hood."),
    ("CI/CD", "the pipeline that builds, tests, and ships code automatically",
     "CI caught the failing test before it ever reached main."),
]

FACT_BANK = [
    "The first computer bug was a real moth, found taped inside a Harvard relay in 1947.",
    "The first computer programmer was Ada Lovelace -- in the 1840s, before computers existed.",
    "Every one of the world's 500 fastest supercomputers runs Linux.",
    "The first webcam was built at Cambridge to watch a coffee pot, so nobody made a wasted trip.",
    "Network email is older than the web -- the first one was sent in 1971.",
    "Nintendo was founded in 1889, selling hand-painted playing cards.",
    "A marathon is 26.2 miles because the 1908 London Olympics stretched the course to finish in front of the royal box.",
    "The Apollo guidance computer had a tiny fraction of the power in the phone in your pocket.",
]


def _day_seed() -> int:
    import datetime as _dt
    return _dt.date.today().timetuple().tm_yday


def daily_word() -> str:
    seed = _day_seed()
    if seed % 2 == 0:
        term, definition, usage = WORD_BANK[(seed // 2) % len(WORD_BANK)]
        return (f"One for your vocabulary. Today's word is {term}: "
                f"that's {definition}. You'd say it like this: {usage}")
    term, definition, usage = WORK_BANK[(seed // 2) % len(WORK_BANK)]
    return (f"One from your Fidelity world. Today's term is {term}: "
            f"that's {definition}. In a sentence: {usage}")


def word_today() -> dict:
    """Today's word as data (term + definition) for the Roku
    board; daily_word() is the spoken form of the same pick."""
    seed = _day_seed()
    if seed % 2 == 0:
        term, definition, _u = WORD_BANK[(seed // 2) % len(WORD_BANK)]
    else:
        term, definition, _u = WORK_BANK[(seed // 2) % len(WORK_BANK)]
    return {"term": term, "def": definition}


def daily_fact() -> str:
    fact = FACT_BANK[_day_seed() % len(FACT_BANK)]
    return f"Fun fact: {fact}"


# --- Fidelity-world bank: his actual job (ICE = pre-trade
# compliance at an asset manager). Alternates daily with the
# tech bank so he builds both vocabularies. ---
WORK_BANK = [
    ("pre-trade compliance", "checking an order against the rules BEFORE it is allowed to execute -- literally what his ICE team builds",
     "ICE checks every order pre-trade, so a rule-breaking order never reaches the market."),
    ("fiduciary", "someone legally bound to put the client's interest ahead of their own",
     "As a fiduciary, the client's interest comes before the firm's."),
    ("benchmark", "the standard a fund's performance is measured against, like the S&P 500",
     "The fund beat its benchmark by a point this year."),
    ("expense ratio", "the yearly fee a fund charges, as a percent of what you have invested",
     "QQQM's expense ratio is 0.15 percent -- that's the cheap kind."),
    ("index fund", "a fund that simply copies an index instead of paying someone to pick stocks",
     "An index fund owns the whole haystack instead of hunting for needles."),
    ("settlement", "the moment a trade officially completes and the money changes hands -- US stocks settle one business day after the trade, called T plus 1",
     "The trade settles tomorrow -- T plus one."),
    ("KYC", "know your customer: verifying who a client actually is before doing business with them",
     "KYC checks happen before the account ever trades."),
    ("AML", "anti-money-laundering: the checks that keep dirty money out of the system",
     "AML flags patterns, not just single big deposits."),
    ("audit trail", "the permanent, timestamped record of who did what -- compliance runs on it",
     "If it isn't in the audit trail, it didn't happen."),
    ("rebalance", "nudging a portfolio back to its target mix after markets move it",
     "We rebalance when equities drift too far overweight."),
    ("AUM", "assets under management -- the total money a firm runs for clients",
     "Fidelity's AUM is measured in the trillions."),
    ("diversification", "spreading risk so no single failure can sink the whole portfolio",
     "Diversification is the only free lunch in investing."),
    ("limit order", "an order that only executes at your price or better -- never worse",
     "He set a limit order so the price couldn't run away from him."),
    ("alpha and beta", "alpha is return above the benchmark; beta is how hard something swings with the market",
     "High beta, no alpha is just expensive wobbling."),
    ("prospectus", "the official document spelling out a fund's strategy, risks, and fees",
     "The prospectus is dry, but it's where the truth lives."),
]


def team_form(team: str) -> str | None:
    """Reporter fuel: the team's most recent result + streak,
    from ESPN's schedule endpoints (verified live Nov 3, 2026).
    'coming off a 4-3 win over Brighton -- two straight wins.'
    Cached 6h; silent None on any failure."""
    sources = {
        "Chelsea": ("https://site.api.espn.com/apis/site/v2/sports/"
                    "soccer/eng.1/teams/363/schedule"),
        "Knicks": ("https://site.api.espn.com/apis/site/v2/sports/"
                   "basketball/nba/teams/ny/schedule"),
    }
    full = {"Chelsea": "Chelsea", "Knicks": "New York Knicks"}[team]         if team in sources else None
    if full is None:
        return None
    at, cached = _cache["form"].get(team, (0.0, None))
    if time.time() - at < 6 * 3600 and cached is not None:
        return cached
    out = None
    try:
        d = _get_json(sources[team])
        done = []
        for ev in d.get("events", []):
            comp = (ev.get("competitions") or [{}])[0]
            if not comp.get("status", {}).get("type", {}).get("completed"):
                continue
            done.append((ev.get("date", ""), comp))
        done.sort(key=lambda x: x[0], reverse=True)
        results = []
        for _, comp in done:
            mine = next((c for c in comp["competitors"]
                         if c["team"]["displayName"] == full), None)
            opp = next((c for c in comp["competitors"]
                        if c["team"]["displayName"] != full), None)
            if mine and opp:
                results.append((bool(mine.get("winner")),
                                mine["score"]["displayValue"],
                                opp["score"]["displayValue"],
                                opp["team"]["displayName"]))
        if results:
            won, ms, os_, opp_name = results[0]
            streak = 0
            for r in results:
                if r[0] == won:
                    streak += 1
                else:
                    break
            words = {2: "two", 3: "three", 4: "four", 5: "five"}
            if won:
                out = f"coming off a {ms}-{os_} win over {opp_name}"
                if streak >= 2:
                    out += f" -- that's {words.get(streak, streak)} straight wins"
            else:
                out = f"coming off a {ms}-{os_} loss to {opp_name}"
                if streak >= 2:
                    out += (f" -- {words.get(streak, streak)} straight losses, "
                            "so they'll want a bounce-back")
    except Exception:
        out = None
    _cache["form"][team] = (time.time(), out)
    return out


def team_form_seq(team: str) -> list:
    """Last five results as W/L/D letters, oldest first --
    the form dots on the morning screen. Same ESPN
    schedule endpoints as team_form; cached 6h."""
    sources = {
        "Chelsea": ("https://site.api.espn.com/apis/site/v2/sports/"
                    "soccer/eng.1/teams/363/schedule"),
        "Knicks": ("https://site.api.espn.com/apis/site/v2/sports/"
                   "basketball/nba/teams/ny/schedule"),
    }
    full = {"Chelsea": "Chelsea", "Knicks": "New York Knicks"}.get(team)
    if full is None:
        return []
    at, cached = _cache.setdefault("formseq", {}).get(team, (0.0, None))
    if time.time() - at < 6 * 3600 and cached is not None:
        return cached
    out = []
    try:
        d = _get_json(sources[team])
        done = []
        for ev in d.get("events", []):
            comp = (ev.get("competitions") or [{}])[0]
            if not comp.get("status", {}).get("type", {}).get("completed"):
                continue
            done.append((ev.get("date", ""), comp))
        done.sort(key=lambda x: x[0], reverse=True)
        for _, comp in done[:5]:
            mine = next((c for c in comp["competitors"]
                         if c["team"]["displayName"] == full), None)
            opp = next((c for c in comp["competitors"]
                        if c["team"]["displayName"] != full), None)
            if not mine or not opp:
                continue
            ms = (mine.get("score") or {}).get("displayValue")
            os_ = (opp.get("score") or {}).get("displayValue")
            if mine.get("winner"):
                out.append("W")
            elif ms is not None and ms == os_:
                out.append("D")
            else:
                out.append("L")
        out.reverse()
    except Exception:
        out = []
    _cache["formseq"][team] = (time.time(), out)
    return out
