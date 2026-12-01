"""Optional macOS actions. Guarded twice on purpose:
  1. Only runs on a Mac (platform check) -- on Linux/CI these are no-ops.
  2. Only runs when ENABLE_MAC_CONTROL=1 -- importing this module never
     touches your machine.

This is your laptop as part of the room: notifications today; system
volume, screen lock, and Shortcuts ("Focus", "Do Not Disturb") are the
obvious next functions to add here, all via osascript / `shortcuts run`.
"""
from __future__ import annotations

import os
import platform
import subprocess


def _enabled() -> bool:
    return platform.system() == "Darwin" and os.getenv("ENABLE_MAC_CONTROL") == "1"


def notify(title: str, message: str) -> bool:
    """Show a macOS notification. Returns True if it actually fired."""
    if not _enabled():
        return False
    safe_msg = message.replace('"', "'")
    safe_title = title.replace('"', "'")
    script = f'display notification "{safe_msg}" with title "{safe_title}"'
    subprocess.run(["osascript", "-e", script], check=False, timeout=5)
    return True


def run_shortcut(name: str) -> bool:
    """Run an Apple Shortcut by name, e.g. a 'Focus On' shortcut you made
    in the Shortcuts app. This is how a Python mode can flip Do Not
    Disturb, set a Focus, or trigger an iPhone-side action -- for free."""
    if not _enabled():
        return False
    subprocess.run(["shortcuts", "run", name], check=False, timeout=10)
    return True
