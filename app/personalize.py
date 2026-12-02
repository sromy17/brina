"""One personalized nudge in the spoken brief (Dec 2, 2026,
his ask): don't just read headlines -- connect ONE of them
to his actual life. "You should check that out -- seems
interesting based on your townhouse selection."

Ollama writes the line when the brain is on, behind a
validation gate (must share a real word with a headline
it was given, one short line, nothing else). A keyword
map over his known interests is the deterministic
fallback, so the nudge survives the model being off.
"""
from __future__ import annotations

import re

# (keywords, why it matters to him) -- order = priority.
INTERESTS = [
    (("mortgage", "interest rate", "federal reserve", "housing",
      "home prices", "real estate", "rate cut", "rate hike"),
     "that one matters for the townhouse hunt"),
    (("ollama", "llama", "local llm", "open-source model",
      "open source model", "ai model", "chatgpt", "openai",
      "anthropic", "artificial intelligence", "language model"),
     "could be useful for BRINA and your AI projects"),
    (("sonos", "smart home", "matter protocol", "homekit",
      "alexa", "smart speaker"),
     "that's right in BRINA's world"),
    (("apple", "macbook", "iphone", "macos"),
     "that's your daily-driver world"),
    (("fidelity", "fintech", "compliance", "banking"),
     "close to your day job on the ICE team"),
    (("unity", "unreal engine", "blender", "game engine"),
     "could feed into The Long Way Home"),
    (("nursing", "hospital", "healthcare", "duke health"),
     "relevant to Sabrina's nursing path"),
]

_PROFILE = (
    "Shravan is a software engineer at Fidelity Investments on the "
    "ICE investment-compliance team. He is building BRINA, a local "
    "AI home assistant running Ollama on his Mac. He is saving to "
    "buy a townhouse near RTP in July 2027 with his girlfriend "
    "Sabrina, a nursing student aiming for a job at Duke Health. "
    "He invests in index funds (VTI, VXUS) and is building a game "
    "called The Long Way Home."
)


def rule_nudge(headlines: list[str]) -> str | None:
    """First headline that matches his interest map, framed."""
    for head in headlines:
        low = f" {head.lower()} "
        for keys, angle in INTERESTS:
            if any(k in low for k in keys):
                title = head.strip().rstrip(".")
                return f"One for you: {title} -- {angle}."
    return None


def _significant_words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]{4,}", text.lower())}


def _validate(line: str, headlines: list[str]) -> str | None:
    line = " ".join((line or "").split()).strip()
    if not line or len(line) > 340 or "http" in line:
        return None
    words = _significant_words(line)
    if not any(words & _significant_words(h) for h in headlines):
        return None  # invented a topic that wasn't in the news
    if not line.endswith((".", "!", "?")):
        line += "."
    return line


def llm_nudge(headlines: list[str]) -> str | None:
    """Ollama writes the nudge; the gate decides if it ships."""
    try:
        from . import llm

        if not llm.enabled() or not llm.healthy():
            return None
        listing = "\n".join(f"- {h}" for h in headlines)
        out = llm.chat([
            {"role": "system", "content":
             "You are BRINA, a home assistant. Write ONE short "
             "spoken sentence connecting ONE of the headlines to "
             "this man's life, like a friend flagging something "
             "for him: 'you should check that out' energy. Use "
             "ONLY a headline you are given. Under 40 words. No "
             "quotes, no preamble, no list."},
            {"role": "user", "content":
             f"About him: {_PROFILE}\n\nHeadlines:\n{listing}"},
        ], num_predict=70)
        return _validate(out or "", headlines)
    except Exception:
        return None


def personal_nudge(headlines: list[str]) -> str | None:
    if not headlines:
        return None
    return llm_nudge(headlines) or rule_nudge(headlines)
