"""Payday radar: his biweekly rhythm (Wednesdays, anchored
on the known Dec 2, 2026 payday) as digest items, so
COMING UP calls the money before it lands. Amount is the
verified take-home; the December bonus is a dated special
(his report: lands after Dec 15)."""
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
ANCHOR = date(2026, 12, 2)
AMOUNT = "$2,295"


def items(today: date | None = None, horizon: int = 16) -> list[dict]:
    today = today or datetime.now(ET).date()
    out = []
    d = ANCHOR
    while d < today:
        d += timedelta(days=14)
    while d <= today + timedelta(days=horizon):
        cnt, x = 0, ANCHOR
        while x <= d:
            if (x.year, x.month) == (d.year, d.month):
                cnt += 1
            x += timedelta(days=14)
        if d == today:
            text = f"Payday today — {AMOUNT}"
        elif cnt >= 3:
            text = f"Payday — 3rd check {AMOUNT}"
        else:
            text = f"Payday — {AMOUNT}"
        out.append({"kind": "payday", "date": d.isoformat(),
                    "text": text})
        d += timedelta(days=14)
    if today <= date(2026, 12, 20):
        out.append({"kind": "payday", "date": "2026-12-16",
                    "text": "Bonus lands after Dec 15"})
    out.sort(key=lambda r: r["date"])
    return out
