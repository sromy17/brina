import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from pathlib import Path

import app.morning as morning

ROOT = Path(__file__).resolve().parent.parent


def test_spending_fold_and_passthrough():
    f = ROOT / "spending.json"
    assert not f.exists() or f.unlink() is None
    data = {"yesterday_total": 12.5, "cycle_spent": 100,
            "categories": [{"name": f"C{i}", "amount": 100 - i}
                           for i in range(8)]}
    f.write_text(json.dumps(data))
    try:
        out = morning._spending()
        assert out is not None and len(out["categories"]) == 6
        assert out["categories"][-1]["name"] == "Other"
        assert out["yesterday_total"] == 12.5
    finally:
        f.unlink()


def test_spending_missing_file_is_none():
    f = ROOT / "spending.json"
    if f.exists():
        f.unlink()
    assert morning._spending() is None


if __name__ == "__main__":
    test_spending_fold_and_passthrough()
    test_spending_missing_file_is_none()
    print("test_spending: PASS")
