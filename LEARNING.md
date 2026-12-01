# The Ladder — how deep the programming actually goes

Plain answers first, then the build order. Each level teaches a real
software concept; nothing here requires buying anything.

## Can you REALLY program the Sonos? Yes — much deeper than play/pause

What we use now (play / pause / volume) is the ground floor. The same
local interface also exposes:

- The **queue**: read it, add to it, clear it, jump to a track
- **Alarms**: create/edit real Sonos alarms from code (time, playlist,
  volume) — a changed wake time becomes one line, not app-tapping
- **Playback settings**: shuffle, repeat, crossfade, EQ (bass/treble),
  loudness
- **Events**: the speaker can *notify your program* when things change
  (track ended, volume changed, playback started). That flips the
  direction: instead of only giving orders, your code can **react** —
  "when the rain track ends, loop it"; "when music starts after 11pm,
  cap the volume". This is event-driven programming, a core skill.
- **Any audio file**: give it a URL and it plays it. Generate the file
  yourself (your Mac's built-in speech, a tone, a recording) and the
  speaker becomes **your program's voice**. Built: `app/announce.py`.
- **Snapshots**: save/restore the full state (see announce.py).

Under the library, the raw protocol is knowable too: a Sonos is a
small computer at `http://<speaker-ip>:1400`. Speaking to it directly
is an HTTP POST with an XML (SOAP) body, e.g. a Pause command goes to
`/MediaRenderer/AVTransport/Control`. Writing one raw request by hand
— no library — is the single best lesson in this whole project:
you'll see exactly what SoCo has been doing for you.

**The limit:** you cannot modify its firmware or operating system.
Sonos decides what the device *is*; you program what it *does*, via
the interfaces it exposes. That is true of almost all consumer
hardware and most professional APIs too.

## Can you REALLY program Alexa? Partly — and the shape is different

- **You cannot** program the Echo device itself: no firmware access,
  no official way to make it speak arbitrary text on demand from your
  code, and no public API to create Routines from code (routines are
  made in Amazon's app, by tapping).
- **You CAN build a real Alexa Skill** — that is actual programming:
  - A **voice model**: intents (what the user wants: RunMode,
    ChangePlans), sample phrases, and slots (which mode, how many
    minutes). Designing this is designing an interface made of speech.
  - **Code in the cloud** (AWS Lambda, Python, free tier): receives a
    JSON request when you speak, decides what to do, and replies with
    speech — including SSML, a markup for *how* it speaks: pauses,
    emphasis, sounds.
  - **The interesting architecture problem:** the Lambda lives on the
    internet; your Mac lives at home with no public address, and you
    should NOT open a port to it. The professional solution is a
    **command mailbox**: the skill writes the command to a small cloud
    store; your Mac *polls* that store every few seconds, picks up
    commands, runs them locally (Sonos steps etc.), and writes back
    "done". Outbound-only connections from home, nothing exposed.
    Building this teaches serverless, polling, and basic security
    design — genuinely resume-grade distributed-systems work.
- What the skill says in reply is fully yours, and announcements /
  routines remain the no-code bridge until the skill exists.

## Can you program the light SWITCH / the hardware itself?

Straight answers:

- **A wall switch has no software.** It is a mechanical break in a
  120V wire. "Programming" a light circuit always means putting a
  controllable relay somewhere in that path (inside a smart switch,
  a smart plug, or a smart bulb) — the relay is what listens.
- **In this apartment: do not rewire wall switches.** It's a rental
  (lease + deposit), and mains wiring is licensed-electrician
  territory in a home you don't own. At the townhouse, smart-switch
  installs become a legitimate owner project (breaker off, tested
  dead, or hire it out — in that order of caution).
- **Do not build homemade mains-voltage switching devices.** A DIY
  relay board on 120V is how projects become fires/insurance events.
  That line does not move, at any level.
- **The creative, safe alternative for THIS room: sense, don't switch.**
  - Your Mac's **camera can verify a lamp**: capture a frame, measure
    brightness in the lamp's region before/after you flip it. The
    manual step becomes *checked* instead of *trusted* — the app's
    room state becomes true, with zero hardware. (Computer vision,
    level 5 below.)
  - The Mac's **microphone** can similarly confirm the fan or rain
    audio is running (sound level / simple fingerprint).
  - Your **phone's presence on Wi-Fi** tells the system home/away;
    Bluetooth proximity hints desk vs bed. Sensing turns manual
    devices into monitored devices, which is most of the value.
- **Low-voltage DIY is the safe hardware playground** (later, if you
  want it): a USB-powered (5V) LED strip + a small microcontroller
  can be programmed pixel-by-pixel and can hurt nobody. That's the
  on-ramp to embedded programming and the MQTT protocol — the same
  protocol real smart-home gear uses. Townhouse era, by his budget.

## The build ladder (in order)

| Level | Build | What it teaches |
|---|---|---|
| 1 ✅ | Unified API + adapters (mock/Hue/Kasa/Sonos) | API design, abstraction |
| 2 ✅ | Room Modes + schedule that suggests, not forces | Product rules in code, state |
| 3 ✅ | Sonos programs: Wake Ramp, Sleep Fade | Timed plans, pure testable functions |
| 4 ✅ starter | **Announcements**: snapshot → speak → restore (`app/announce.py`, `scripts/announce.py`) | State save/restore, generating + serving media, pipelines |
| 4.5 | One raw Sonos request by hand (SOAP, no library) | What libraries hide: HTTP, XML, protocols |
| 5 | Camera-verified lamps + sound check | Sensors, basic computer vision, closing the loop |
| 6 | Alexa Skill + command mailbox | Voice UI, serverless, polling, security design |
| 7 | Room log (SQLite) + pattern review: the schedule learns from taps/skips | Data modelling, simple analytics, honest "AI" |
| 8 | Presence (phone on Wi-Fi / Bluetooth hints) driving suggestions | Event sources, signal vs noise |
| 9 | Townhouse: per-lamp smart plugs/switches, low-voltage DIY lighting, MQTT | Embedded + owning the hardware layer at last |

## Working method (how we learn while building)
For each level: (1) run the dry-run / read the plan, (2) read the one
core file together section by section, (3) he changes one real value
(a volume, a step, a phrase) himself and re-runs it, (4) only then
the next level. Understanding first, speed second — his call that
this is a learning project, not just a finished product.
