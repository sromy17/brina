"""Intent routing (OLLAMA-PLAN.md) -- DESIGN LAW: the LLM
interprets, BRINA's code executes.

  1. FAST PATH: a phrasebook of the commands he actually
     says. 0ms, deterministic, the model is never consulted.
  2. LLM FALLBACK: free-form text goes to llama3.1:8b with a
     closed intent vocabulary; it must answer with ONE JSON
     object.
  3. VALIDATION GATE: whatever the model returns is checked
     against the allowlist (actions, mode/playlist enums,
     volume clamped 0-50). Anything off-spec becomes a
     clarify -- a guessed action is never executed.
  4. GROUNDING: questions are answered only from a context
     pack built by existing data functions. The model
     phrases; the data decides.
"""
from __future__ import annotations

import json
import re

MODES = ("work", "relax", "workout", "sleep", "off")
PLAYLISTS = ("relax", "work", "workout")
ACTIONS = ("activate_mode", "play_music", "stop", "set_volume",
           "brief", "answer", "clarify")

_FAST = [
    (r"\b(sleep mode|wind down|going to bed|bed ?time)\b",
     {"action": "activate_mode", "mode": "sleep"}),
    (r"\b(workout mode|gym mode|gym time)\b",
     {"action": "activate_mode", "mode": "workout"}),
    (r"\b(work mode|lock in|focus mode|deep work)\b",
     {"action": "activate_mode", "mode": "work"}),
    (r"\b(relax mode|make it cozy|cozy in here|chill mode)\b",
     {"action": "activate_mode", "mode": "relax"}),
    (r"\b(gym music|workout music|workout playlist)\b",
     {"action": "play_music", "playlist": "workout"}),
    (r"\b(work music|focus music|coding music)\b",
     {"action": "play_music", "playlist": "work"}),
    (r"\b(something chill|chill music|relaxing music|relax playlist)\b",
     {"action": "play_music", "playlist": "relax"}),
    (r"\bplay (some )?music\b",
     {"action": "play_music", "playlist": "relax"}),
    (r"\b(brief|briefing)\b",
     {"action": "brief"}),
]

_VOLUME = re.compile(r"volume\D{0,12}(\d{1,3})", re.I)
_UP_DOWN = re.compile(r"\b(turn it up|louder|volume up)\b", re.I)
_DOWN = re.compile(r"\b(turn it down|quieter|volume down)\b", re.I)


def fast_path(text: str) -> dict | None:
    raw = text.lower().strip()
    if raw.startswith(("stop", "pause", "quiet", "silence")):
        return {"action": "stop"}
    t = " " + raw + " "
    m = _VOLUME.search(t)
    if m:
        return {"action": "set_volume",
                "volume": max(0, min(50, int(m.group(1))))}
    if _UP_DOWN.search(t):
        return {"action": "set_volume", "delta": 8}
    if _DOWN.search(t):
        return {"action": "set_volume", "delta": -8}
    for pattern, action in _FAST:
        if re.search(pattern, t):
            return dict(action)
    return None


_SYSTEM = """You are BRINA's intent router. Reply with ONE JSON object and nothing else.

Allowed objects:
{"action":"activate_mode","mode":"work|relax|workout|sleep|off"}
{"action":"play_music","playlist":"relax|work|workout"}
{"action":"stop"}
{"action":"set_volume","volume":0-50}
{"action":"brief"}
{"action":"answer","text":"a short spoken answer, at most 45 words"}
{"action":"clarify"}

For questions, answer ONLY from the CONTEXT below. If the context does not contain the answer, reply {"action":"clarify"}. Never invent facts, times, scores, or prices."""


def validate(obj) -> dict:
    """The gate. Anything off-spec becomes a clarify."""
    if not isinstance(obj, dict):
        return {"action": "clarify"}
    action = obj.get("action")
    if action not in ACTIONS:
        return {"action": "clarify"}
    if action == "activate_mode":
        if obj.get("mode") not in MODES:
            return {"action": "clarify"}
        return {"action": action, "mode": obj["mode"]}
    if action == "play_music":
        if obj.get("playlist") not in PLAYLISTS:
            return {"action": "clarify"}
        return {"action": action, "playlist": obj["playlist"]}
    if action == "set_volume":
        try:
            v = int(obj.get("volume"))
        except Exception:
            return {"action": "clarify"}
        return {"action": action, "volume": max(0, min(50, v))}
    if action == "answer":
        text = str(obj.get("text") or "").strip()
        if not text:
            return {"action": "clarify"}
        return {"action": action, "text": text[:400]}
    return {"action": action}


def _parse_model_json(raw: str | None) -> dict:
    if not raw:
        return {"action": "clarify"}
    try:
        start, end = raw.index("{"), raw.rindex("}")
        return validate(json.loads(raw[start:end + 1]))
    except Exception:
        return {"action": "clarify"}


def context_pack() -> str:
    """Grounding data, built ONLY from existing functions."""
    lines = []
    try:
        from .brief import brief_data
        d = brief_data()
        w = d.get("weather") or {}
        if w:
            lines.append(f"Weather in Durham: {w.get('temp')} degrees, "
                         f"{w.get('sky')}, high {w.get('high')}, "
                         f"low {w.get('low')}, rain {w.get('rain_pct')}%.")
        for c in (d.get("calendar") or [])[:5]:
            lines.append(f"Calendar: {c}")
        for f in (d.get("fixtures") or [])[:4]:
            lines.append(f"Fixture: {f.get('text', '')} "
                         f"({f.get('league', '')}, {f.get('time', '')})")
    except Exception:
        pass
    try:
        from .fixtures import todays_scores
        for s in todays_scores()[:4]:
            lines.append(
                f"Score: {s.get('away')} {s.get('away_score')} at "
                f"{s.get('home')} {s.get('home_score')} "
                f"({s.get('state')}, {s.get('detail') or s.get('time_label')})")
    except Exception:
        pass
    try:
        from .brief_extras import etf_quotes
        for q in etf_quotes():
            lines.append(f"{q['symbol']}: ${q['price']} "
                         f"({q['change_pct']:+.2f}% today)")
    except Exception:
        pass
    try:
        from .brief_extras import tech_headlines_rich
        rich = tech_headlines_rich(5)
        if rich:
            lines.append("Today's tech stories (the user may "
                         "ask to hear more about any of these):")
            for r in rich:
                line = "- " + (r.get("title") or "")
                if r.get("desc"):
                    line += " -- " + r["desc"][:220]
                lines.append(line)
    except Exception:
        pass
    return "\n".join(lines) if lines else "No live context available."


def route(text: str, llm_chat=None, llm_ok=None) -> dict:
    """text -> validated action dict (with a 'source' tag)."""
    hit = fast_path(text)
    if hit:
        return {**hit, "source": "fast"}
    from . import llm as _llm
    chat = llm_chat or _llm.chat
    ok = llm_ok or _llm.healthy
    try:
        if not ok():
            return {"action": "clarify", "source": "offline"}
    except Exception:
        return {"action": "clarify", "source": "offline"}
    raw = chat([
        {"role": "system",
         "content": _SYSTEM + "\n\nCONTEXT:\n" + context_pack()},
        {"role": "user", "content": text},
    ], num_predict=120)
    return {**_parse_model_json(raw), "source": "llm"}
