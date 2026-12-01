# Next BRINA session — Always-On (launchd) + Morning Brief calendar beat

_Prepared Nov 3, 2026 (evening), after the session where Arrival Detection,
arrival music, the Morning Brief (weather + fixtures), and match alerts all
went live. This guide picks up exactly where that session left off._

## Where things stand (verified in-room, Nov 3)

- **Modes slimmed to 4** — Work, Relax, Sleep, Off. Mock adapters removed in
  real mode. Dashboard wart left: Scenes buttons still render but act on
  nothing — hide them in a future dashboard pass.
- **Arrival Detection v1 VERIFIED** — `scripts/presence_watch.py`: AWAY after
  unseen window, departure wind-down, ARRIVAL greeting in Isabella's voice
  through the announce pipeline, snapshot restored. Then extended the same
  evening: on arrival, if the Sonos is idle, relax music starts (queue,
  volume 28); departure pauses **only** music BRINA started.
- **Morning Brief BUILT** — `scripts/morning_brief.py`: Durham weather
  (Open-Meteo, live-tested: 70°, clear, high 75 / low 46) + Knicks/Chelsea
  fixtures + one compact big-games line. `--sonos` speaks it.
  **Only missing section: calendar** (see Part 2).
- **Match alerts ARMED** — `scripts/match_alerts.py`: polls every 10 min,
  announces 30 min before Knicks/Chelsea games and elite-vs-elite matchups
  (his pool, incl. El Clásico by name).

## The problem this session solves

Both watchers currently live in **terminal tabs**. Close the tab, close the
laptop, reboot, or let the Mac sleep through the wrong moment — BRINA is
silently off duty. That breaks his design law ("assistance, not more work
for me"): a system he has to babysit is work.

**Tonight's stopgap (already told to him in-session):** relaunch presence
with the daily timer and leave both tabs open:

```
PHONE_IP=<his phone IP> PRESENCE_AWAY_AFTER=600 python scripts/presence_watch.py
python scripts/match_alerts.py
```

## Part 1 — Always-On via launchd (~20 min, learn-while-doing)

macOS's built-in scheduler is `launchd`. A LaunchAgent plist in
`~/Library/LaunchAgents/` = "run this at login, restart it if it dies."
Two agents: `com.brina.presence` and `com.brina.matchalerts`.

Template (one per watcher — fill in placeholders **on his Mac only**):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.brina.presence</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/zsh</string>
    <string>-lc</string>
    <string>cd ~/Downloads/home-control-starter &amp;&amp; source .venv/bin/activate &amp;&amp; PHONE_IP=__PHONE_IP__ PRESENCE_AWAY_AFTER=600 python scripts/presence_watch.py</string>
  </array>
  <key>RunAtLoad</key>
  <true/>
  <key>KeepAlive</key>
  <true/>
  <key>StandardOutPath</key>
  <string>/tmp/brina-presence.log</string>
  <key>StandardErrorPath</key>
  <string>/tmp/brina-presence.log</string>
</dict>
</plist>
```

Rules that are NOT optional:

- **His phone IP never goes in this repo, in chat, or in any guide** — it is
  typed only on his Mac (project law: identifiers via env only, never
  recorded). The plist lives in `~/Library/LaunchAgents/` on his Mac, which
  is why the IP can live there and nowhere else.
- Same template for match alerts: label `com.brina.matchalerts`, command
  `python scripts/match_alerts.py`, log `/tmp/brina-matchalerts.log`.
- Load / unload:
  `launchctl load ~/Library/LaunchAgents/com.brina.presence.plist`
  `launchctl unload ~/Library/LaunchAgents/com.brina.presence.plist`
- Verify: close BOTH terminal tabs, toggle phone Wi-Fi off/on, confirm the
  greeting still fires and the log in /tmp grows. Only then is v1 retired.
- Honest envelope stays: launchd does not wake a sleeping Mac. Presence
  still guards the room when the Mac is home and awake — same as v1.

## Part 2 — Morning Brief calendar beat (his ~2 min, any time)

The brief already supports it: `BRINA_CALENDAR_ICS` env var, comma-separated
secret iCal feeds (his + the shared S² calendar). Steps were given in-session
Nov 3: Google Calendar → Settings → his calendar → Integrate calendar →
Secret address in iCal format → paste **in terminal only, never in chat**.

Known v1 limit to say out loud: recurring events announce only on their
first date (no RRULE expansion yet).

**Trip safety:** the Dec 18–21 mountain trip stays OFF the shared calendar,
so it can never leak into a brief Sabrina might hear. Do not change that.

Optional Part 2b (only if Part 1 lands clean): a third LaunchAgent that
runs `python scripts/morning_brief.py --sonos` at ~7:00 AM weekdays —
schedule only *suggests*, per design law, so first version runs on school/
workdays only and he can unload it in one command if it annoys him.

## Not in this session

- Room Log v1 — PARKED by his call Nov 3 (feeds a future feature only).
- Smart bulbs/plugs — his call: $0 until the townhouse.
- Echo unlock/root (Session 4 decision) — untouched until he picks.
