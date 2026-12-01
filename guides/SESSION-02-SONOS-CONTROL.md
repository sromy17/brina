# Session 2 — Sonos Control From the Mac (guided, live)

Preconditions — check before starting:
- You are at home, at the Mac.
- The Mac is on the **same Wi-Fi network as the Sonos** (the speaker
  was seen at 10.5.1.247; if the Mac's own IP does not start with
  10.5.1., you are likely on a different network — stop and say so).
- VPN off (a VPN hides local devices from discovery).
- The project is unzipped on the Mac.

What success looks like: your speaker's name ("Bedroom") and address
appear from a command you ran, then you change its volume from the
terminal and hear it change. Nothing is installed on the speaker;
the Mac is just talking to it over Wi-Fi.

## Step 1 — Set up the project (one time)
In Terminal, from inside the unzipped `home-control-starter` folder:
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-real.txt
```
What this does, in plain terms: makes a private Python workspace for
this project and installs two sets of libraries — the web server,
and the Sonos/Kasa libraries (that's the `-real` file; `soco` is the
Sonos one). Nothing leaves the machine.

## Step 2 — Discovery (the speaker introduces itself)
```
python scripts/discover.py
```
Expected: a "Sonos: 1 found" line naming **Bedroom** with an IP
address. What just happened: your Mac sent a shout onto the local
network ("any Sonos here?") using the same discovery method your
phone app uses, and the speaker answered. If it finds nothing:
check the preconditions (same Wi-Fi, VPN off), then say what it
printed — do not start changing router settings.

## Step 3 — First command (guided live in chat)
We read the speaker's current status first (read-only), then set one
volume change, then play/pause once. Commands for this step are
given live in the session, one at a time, each explained before it
runs — per the learning agreement, no copy-pasting a block blind.

## Done when
Discovery found "Bedroom", and one volume change you made from the
terminal was audible in the room. Session 3 (announcements) follows.

## RESULTS — completed Nov 3, 2026, live from his Mac
- Install clean (soco 0.32.1, python-kasa 0.7.7) in a venv on the
  Mac's system Python 3.9; the urllib3 NotOpenSSLWarning is
  cosmetic (macOS LibreSSL) — ignore it.
- Discovery: **Sonos: 1 found — Bedroom, 10.5.1.247**, first try.
- Read: volume 11, state STOPPED.
- **Write: `s.volume = 25` moved the slider in his Sonos app —
  first hardware command, confirmed by him in the room.**
- `play_uri` to a SomaFM radio stream failed twice (https and
  http) with **UPnP Error 714 Illegal MIME-Type from the speaker**
  — the speaker rejects that stream's type label (its address has
  no real file ending). Debugging lesson used live: read tracebacks
  bottom-up; the last line is the truth. For playback tests use
  the speaker's own queue or direct audio-file URIs, not that
  stream.
- `s.play()` resumed his queued rain; `s.pause()` halted it;
  final read: **volume 25, state STOPPED** (streams report STOPPED
  rather than PAUSED_PLAYBACK after pause — label quirk, noted).
Session 2 complete. Next: Session 3 — announcements.
