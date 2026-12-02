import os, sys
from datetime import date
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import brief, brief_extras
from app.announce import power_greeting


def test_payday_today():
    out = brief.payday_line(today=date(2026, 12, 2))
    assert out and "Today is payday" in out
    assert "check your checking account" in out


def test_payday_countdown():
    out = brief.payday_line(today=date(2026, 12, 10))
    assert out and "in 6 days" in out


def test_market_line(monkeypatch=None):
    import app.markets as mk
    orig_bs, orig_gm = mk.benchmark_spark, mk.get_markets
    mk.benchmark_spark = lambda: ([1.0, 2.0], 0.8)
    mk.get_markets = lambda: [{"symbol": "VTI", "change_pct": 0.5}]
    try:
        out = brief.market_day_line()
        assert out and "S and P is up" in out and "V T I is up" in out
    finally:
        mk.benchmark_spark, mk.get_markets = orig_bs, orig_gm


def test_word_today_shape():
    w = brief_extras.word_today()
    assert w["term"] and w["def"]


def test_greeting_bands():
    assert "Good morning" in power_greeting(hour=8)
    assert "Good afternoon" in power_greeting(hour=13)
    assert "Welcome home" in power_greeting(hour=19)


if __name__ == "__main__":
    test_payday_today(); test_payday_countdown(); test_market_line()
    test_word_today_shape(); test_greeting_bands()
    print("test_daypart: PASS")
