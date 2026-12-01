"""Ollama client (OLLAMA-PLAN.md, Dec 1, 2026 build) -- the
local brain's phone line. Same Mac, http://127.0.0.1:11434,
llama3.1:8b (the model Shravan runs for Sure), $0, local-only.

Env-gated: BRINA_LLM=on turns the layer on at all. When it
is off or Ollama is down, everything else in BRINA works
exactly as before -- this layer is an add-on, never a
dependency (the spec's failure-honesty law).
"""
from __future__ import annotations

import json
import os
import time
import urllib.request

_health_cache = {"ok": False, "at": 0.0}


def enabled() -> bool:
    return os.environ.get("BRINA_LLM", "").lower() == "on"


def _base() -> str:
    return os.environ.get("BRINA_OLLAMA_URL",
                          "http://127.0.0.1:11434").rstrip("/")


def _model() -> str:
    return os.environ.get("BRINA_OLLAMA_MODEL", "llama3.1:8b")


def healthy() -> bool:
    """GET /api/tags with a 1.5s timeout, cached 30s. False
    whenever the layer is disabled -- callers treat 'not
    healthy' as 'no brain today', never as an error."""
    if not enabled():
        return False
    now = time.time()
    if now - _health_cache["at"] < 30:
        return _health_cache["ok"]
    ok = False
    try:
        req = urllib.request.Request(_base() + "/api/tags")
        with urllib.request.urlopen(req, timeout=1.5) as resp:
            ok = resp.status == 200
    except Exception:
        ok = False
    _health_cache.update(ok=ok, at=now)
    return ok


def chat(messages: list[dict], num_predict: int = 60,
         timeout: float = 8.0) -> str | None:
    """One non-streaming chat completion. Temperature 0.1 --
    this is a router, not a poet. None on any failure."""
    if not enabled():
        return None
    try:
        body = json.dumps({
            "model": _model(),
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0.1,
                        "num_predict": num_predict},
        }).encode()
        req = urllib.request.Request(
            _base() + "/api/chat", data=body,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read())
        return (data.get("message") or {}).get("content") or None
    except Exception:
        return None
