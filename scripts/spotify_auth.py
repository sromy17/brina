#!/usr/bin/env python3
"""One-time Spotify authorization for BRINA (run on the Mac).

    python scripts/spotify_auth.py

Before running: create a free app at developer.spotify.com
(Dashboard -> Create app; name it BRINA; Redirect URI exactly:
http://127.0.0.1:8888/callback ; check the Web API box). The
script asks for that app's Client ID and Secret (typed here, in
YOUR terminal -- never in chat), opens the Spotify approval page
in your browser, catches the redirect on a tiny local server,
and saves the tokens to ~/.brina/spotify.json (perms 600).
After this, BRINA refreshes the token itself; you never do
this again unless you revoke access.
"""
from __future__ import annotations

import getpass
import http.server
import json
import threading
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

REDIRECT = "http://127.0.0.1:8888/callback"
SCOPES = "user-read-playback-state user-modify-playback-state"
CONFIG = Path.home() / ".brina" / "spotify.json"

_code: dict = {}


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        params = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        if "code" in params:
            _code["code"] = params["code"][0]
            body = b"BRINA is authorized. You can close this tab."
        else:
            body = b"No code in that redirect -- try the auth script again."
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def main() -> int:
    client_id = input("Spotify app Client ID: ").strip()
    client_secret = getpass.getpass("Spotify app Client Secret (hidden): ").strip()
    url = "https://accounts.spotify.com/authorize?" + urllib.parse.urlencode({
        "client_id": client_id, "response_type": "code",
        "redirect_uri": REDIRECT, "scope": SCOPES,
    })
    server = http.server.HTTPServer(("127.0.0.1", 8888), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print("Opening Spotify in your browser -- approve the BRINA app...")
    webbrowser.open(url)
    import time
    for _ in range(120):
        if "code" in _code:
            break
        time.sleep(1)
    server.shutdown()
    if "code" not in _code:
        print("No approval received in 2 minutes. Run it again when ready.")
        return 1
    body = urllib.parse.urlencode({
        "grant_type": "authorization_code", "code": _code["code"],
        "redirect_uri": REDIRECT,
        "client_id": client_id, "client_secret": client_secret,
    }).encode()
    req = urllib.request.Request(
        "https://accounts.spotify.com/api/token", data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.load(r)
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps({
        "client_id": client_id, "client_secret": client_secret,
        "refresh_token": data["refresh_token"],
        "access_token": data["access_token"],
        "expires_at": 0,
    }))
    CONFIG.chmod(0o600)
    import time as _t
    cfg = json.loads(CONFIG.read_text())
    cfg["expires_at"] = _t.time() + data.get("expires_in", 3600)
    CONFIG.write_text(json.dumps(cfg))
    print(f"Saved to {CONFIG} -- BRINA can now play Spotify on your speaker.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
