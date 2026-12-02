from app import personalize as pz


def test_rule_matches_townhouse():
    out = pz.rule_nudge(["Mortgage rates slip again this week"])
    assert out and "townhouse" in out


def test_rule_matches_ai():
    out = pz.rule_nudge(["New open-source model beats benchmarks"])
    assert out and "BRINA" in out


def test_rule_no_match_is_none():
    assert pz.rule_nudge(["Local bakery wins award"]) is None


def test_empty_is_none():
    assert pz.personal_nudge([]) is None


def test_validate_rejects_invented_topic():
    assert pz._validate(
        "You should check out the new rocket launch today.",
        ["Mortgage rates slip again"]) is None


def test_validate_accepts_real_reference():
    out = pz._validate(
        "You should check out the mortgage rates story -- "
        "that matters for the townhouse hunt",
        ["Mortgage rates slip again"])
    assert out and out.endswith(".")


def test_llm_off_falls_back_to_rule(monkeypatch):
    from app import llm
    monkeypatch.setattr(llm, "enabled", lambda: False)
    out = pz.personal_nudge(["Sonos announces a new speaker"])
    assert out and "BRINA" in out
