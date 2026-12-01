"""Intent routing tests: the fast path NEVER consults the
model, the gate rejects anything off-spec, and an offline
brain turns questions into an honest clarify."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app.intents as intents


def boom(*a, **k):
    raise AssertionError("the model must not be consulted")


def main():
    # Fast path purity (chat AND health both booby-trapped).
    cases = {
        "lock in": {"action": "activate_mode", "mode": "work"},
        "make it cozy in here": {"action": "activate_mode", "mode": "relax"},
        "wind down": {"action": "activate_mode", "mode": "sleep"},
        "gym music": {"action": "play_music", "playlist": "workout"},
        "something chill": {"action": "play_music", "playlist": "relax"},
        "stop": {"action": "stop"},
        "give me the brief": {"action": "brief"},
        "volume 20": {"action": "set_volume", "volume": 20},
        "set volume to 99": {"action": "set_volume", "volume": 50},
        "turn it up": {"action": "set_volume", "delta": 8},
    }
    for text, want in cases.items():
        got = intents.route(text, llm_chat=boom, llm_ok=boom)
        assert got.pop("source") == "fast"
        assert got == want, (text, got, want)

    # LLM path: a grounded answer passes the gate.
    def fake_chat(messages, num_predict=60):
        assert "CONTEXT" in messages[0]["content"]
        return '{"action":"answer","text":"Rain likely after 4 PM."}'
    got = intents.route("is it gonna rain today?",
                        llm_chat=fake_chat, llm_ok=lambda: True)
    assert got == {"action": "answer",
                   "text": "Rain likely after 4 PM.",
                   "source": "llm"}, got

    # Off-spec model output becomes a clarify, never an action.
    for raw in ('{"action":"launch_missiles"}',
                '{"action":"activate_mode","mode":"party"}',
                '{"action":"play_music","playlist":"metal"}',
                'I think you should relax!!',
                '',
                '{"action":"set_volume","volume":"loud"}'):
        got = intents.route("do the thing",
                            llm_chat=lambda m, num_predict=60, r=raw: r,
                            llm_ok=lambda: True)
        assert got["action"] == "clarify", (raw, got)

    # Model volume is clamped by the gate.
    got = intents.route("loud please",
                        llm_chat=lambda m, num_predict=60:
                        '{"action":"set_volume","volume":500}',
                        llm_ok=lambda: True)
    assert got == {"action": "set_volume", "volume": 50,
                   "source": "llm"}, got

    # Brain offline: a question is an honest clarify.
    got = intents.route("what's on my calendar?",
                        llm_chat=boom, llm_ok=lambda: False)
    assert got == {"action": "clarify", "source": "offline"}, got

    print("INTENTS PASS: fast-path purity + gate + offline honesty")


if __name__ == "__main__":
    main()
