# BRINA — Home Control

A starter app to control your lights and Sonos from one place — built to
run in **mock mode with zero hardware**, then go real at home by flipping
one config value.

Stack: Python + FastAPI backend, tiny vanilla-JS web UI (no build step).
That matches how you already work: backend API first, UI as a thin client.

**Project docs:** `ROOM.md` (his actual room, lamp roles, schedule, and
the flexibility law), `SONOS.md` (maximising the Sonos all day),
`ALEXA.md` (routines that make the Echo the voice front-end for every mode).

## What your photos told us (Nov 3)

Your lamps are **not smart yet** — and that's normal and fixable:

- Photo 1: table lamp with a frosted globe bulb (IKEA-style), standard screw base
- Photo 2: table lamp with a clear Edison **filament globe** bulb, standard screw base
- Photo 3: lamp socket label — **LED max 12W / incandescent max 60W**, standard
  **E26 medium screw base**

So there is nothing for code to talk to *yet*. You have two ways to make
each lamp controllable, and you can mix them:

| Option | Cost-ish | You get | Best for |
|---|---|---|---|
| **Smart plug** (e.g. TP-Link Kasa EP25, Matter) | ~$12-15 each | On/off only, keep your exact bulb/look | The filament lamp — its look *is* the point |
| **Smart bulb** (E26, ≤12W — almost all are 9-11W) | ~$10-25 each | On/off + dimming + warm/cool (and colour if you buy colour) | The frosted globe lamp, any shaded lamp |

Rule if you use smart bulbs: leave the lamp's physical switch ON forever.
The app/bulb does the switching. If someone turns the lamp off at the knob,
the bulb goes offline — every smart-home owner learns this once.

**His call (Nov 3): NO purchases for now** — every dollar is being
saved toward the townhouse. Smart plugs/bulbs are a *townhouse-era*
upgrade. When that time comes: one smart plug **per lamp** (not per
cord), because his lamps have different jobs — see `ROOM.md` for the
lamp roles. The rest of this project is built to be worth using at $0
until then.

## Extension cords — and your under-desk LED rope

What his photos show: one black **GE power strip that HAS its own
rocker switch** (a free "zone actuator" — one flip powers its strip),
and one compact **3-way tap with NO switch** (plug/unplug is the only
control — which is why the table light gets plugged in and out by hand).

Cord rules that still hold:
- Anything sharing a cord/strip shares its power. A strip's switch
  flips everything on it — including chargers and Alexa if they're
  on it — so strips are for gear that shares a fate, nothing else.
- **Per-lamp control is the law** (lamp roles, `ROOM.md`): the tall
  Zoom lamp and the calm bedside lamp are almost never wanted
  together, so no design may merge them into one "all lights" zone.
- Load is a non-issue: LED lamps (~9W each) plus the LED rope are
  trivial next to a strip's rating. No heaters on these strips.

**Your under-desk light:** it's a Better Homes & Gardens 16.4-ft
warm-white LED flex/rope light, plug-in, manual — also non-smart, so
code can't reach it directly. In modes it's a named manual step, and
it pairs with the bedside lamp as the calm night pair.

## Quick start (mock mode — try it anywhere)

```bash
cd home-control-starter
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open:
- UI: http://localhost:8000
- Interactive API docs (try the endpoints in your browser): http://localhost:8000/docs
- Health: http://localhost:8000/api/health

You'll see your two lamps (modelled on your photos), a desk LED, a kitchen
light, and a mock Sonos. Toggle them, move the sliders, tap the scenes:
**Movie, Work/Focus, Morning, All Off.**

Tests (mock mode, no hardware):

```bash
pip install pytest
pytest -q
```

## What You Can Do Today Without Buying Hardware

Buying nothing is a design constraint, not a blocker. Here's what's
actually programmable in the room with gear you already own:

**Programmable right now, for real:**
- **Sonos** — play/pause/volume/grouping from code (`soco`, local). Already an adapter here.
- **Your MacBook** — it's the controller. Python + Apple Shortcuts + `osascript`
  can fire notifications, run a Focus/Do-Not-Disturb shortcut, lock the
  screen, open your work setup. See `app/mac_control.py` (opt-in with
  `ENABLE_MAC_CONTROL=1`, Mac only).
- **Alexa / Echo** — free as a *trigger*: Alexa Routines (in the Alexa app)
  and later a free-tier Smart Home Skill. Alexa listens, your code acts.
- **Your phone** — iPhone Shortcuts can hit this app's API, so a home-screen
  button or a printed QR code by the desk becomes a "mode button" for free.

**Not programmable directly — but still part of the system:**
- The two table lamps and the under-desk LED rope have no chip. Room Modes
  handle them honestly as **manual steps**: the code does everything it
  can, then gives you exactly one physical action ("flip the desk LED
  switch ON") and tracks it once you tap it off.

### Room Modes

```bash
python room.py work            # dry run: see the plan + manual checklist
python room.py movie --sonos   # at home: actually drive the Sonos too
python room.py sleep --yes     # skip prompts
```

Or tap a mode in the web UI — automated steps execute, manual steps
appear as a checklist. Modes: **Work/Focus, Movie, Morning, Sleep.**

Modes are defined in `app/room_modes.py`. When the townhouse budget
opens up and smart plugs arrive, each manual step becomes automated —
the modes, UI, and CLI do not change. Build the software now, drop the
hardware in later.

## How it's built

```
static/            Web UI -- talks ONLY to /api, never to a brand
  index.html  app.js  style.css
app/
  main.py          FastAPI routes + adapter registry + scene runner
  models.py        THE common device shape (light / speaker)
  scenes.py        Movie / Work / Morning / All Off -- edit freely
  config.py        Reads .env
  adapters/
    base.py        The contract every brand must implement
    mock.py        Fake devices, in-memory (default)
    hue.py         Philips Hue Bridge, local API
    kasa.py        TP-Link Kasa plugs/bulbs, local discovery
    sonos.py       Sonos via SoCo, local discovery
scripts/discover.py  "What can my network actually see?"
tests/test_api.py
```

**The one idea to take away:** routes → adapter → brand. A new brand is
one new file in `adapters/` implementing `list_devices()` and
`set_light()` (and play/pause/volume if it's a speaker). Nothing else changes.

## Going real (at home, on your home Wi-Fi)

The server **must run on the same network as the devices** — your laptop
at home, a Raspberry Pi, a mini-PC. A cloud server cannot see your Sonos
or Kasa plugs; discovery is local broadcast/multicast.

```bash
pip install -r requirements-real.txt
cp .env.example .env      # set ADAPTER_MODE=real
python scripts/discover.py   # first: prove your network sees your gear
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Kasa smart plugs (your likely first step)
1. Set the plug up in the Kasa app once, connect it to your Wi-Fi.
2. Leave the lamp switched ON, control power via the plug/app.
3. Nothing to configure here — discovery finds it. If discovery is flaky
   (some routers block broadcast), pin IPs in `.env`: `KASA_DEVICE_IPS=...`

### Philips Hue (if you go the smart-bulb + Bridge route)
1. Bridge IP: Hue app → Settings → My Hue system.
2. Get an API key: press the round button on the bridge, then POST
   `{"devicetype":"home-control#laptop"}` to `http://<bridge-ip>/api`.
   The returned `username` goes in `.env` as `HUE_API_KEY`.

### Sonos
No config. SoCo discovers it like in `scripts/discover.py`. Play/pause
and volume in the UI map straight to the speaker. Note: SoCo controls
playback/volume/grouping — picking a specific Spotify track needs the
Sonos/Spotify cloud APIs, which is a later project.

## Alexa — how it fits (read this before coding anything)

Alexa is an **input** to this system, not a device this app controls.

```
"Alexa, turn on the living room lamp"
        → Alexa  →  (Home Assistant, or an Alexa Smart Home Skill)
        →  this app's API  →  adapter  →  lamp
```

Two practical routes, in order:
1. **Easiest:** Home Assistant in the middle. It can expose this app's
   devices (or the plugs/bulbs directly) to Alexa, so voice works with
   no AWS code. Good if you just want it to *work*.
2. **Learning route:** Build an Alexa Smart Home Skill — AWS Lambda that
   receives Alexa's `TurnOn`/`TurnOff` directives and calls your API.
   Your API would need to be reachable securely (don't just port-forward
   this starter to the internet — it has no auth yet).

Sonos + Alexa note: Sonos already has its own Alexa integration for music.
You don't need to rebuild that here.

## Safety / limits of this starter

- **No auth.** It's for your home LAN only. Do not expose it to the internet.
- Mock state and scene state reset on restart. Real adapters read live
  state from the devices, so that stops mattering in real mode.
- Hue colour (RGB) is left as a TODO on purpose — see below.

## Exercises (good next coding steps, in order)

1. **Hue RGB → XY:** Hue takes CIE xy colour, not RGB. Implement the
   conversion in `app/adapters/hue.py`.
2. **Rooms for Hue:** the v1 `/lights` endpoint has no rooms. Pull
   `/groups` and map lights to rooms in the Hue adapter.
3. **A new scene:** add a "Sabrina's coming over" / date-night scene in
   `app/scenes.py` — warm, dim, Sonos low.
4. **A new adapter:** LIFX, IKEA DIRIGERA, or your desk LED strip via a
   SwitchBot/Broadlink IR blaster — follow `adapters/base.py`.
5. **Persistence + auth:** SQLite for preferences, and a simple token
   before you ever think about access from outside home.

## Troubleshooting

- **Discover finds nothing:** same Wi-Fi? VPN off? Router "AP/client
  isolation" off? Try `scripts/discover.py` on the laptop first.
- **Lamp "offline" with a smart bulb:** someone used the physical knob.
  Switch it back on and control it from the app.
- **Plug works in Kasa app but not here:** pin its IP in `.env` and give
  it a DHCP reservation in your router so the IP stops changing.
