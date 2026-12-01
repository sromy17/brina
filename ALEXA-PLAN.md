# ALEXA-PLAN — the Echo's future + one cohesive room

Written Nov 4, 2026. Sources: ALEXA.md, HARDWARE.md, BRINA.md, and
the two Nov 3, 2026 research reports in `~/workspace/research_notes/`
(echo-sonos-jailbreak-research, biscuit-unlock-and-sonos-voice-verificat).
Nothing in here is built yet. This is the decision document for
Session 4.

The setup, in one paragraph: the Echo Dot (2nd Gen, 2016, "biscuit",
stock, untouched) is a good microphone with Amazon's brain. The Sonos
One (Gen 2) is a good speaker that BRINA already drives locally —
modes, the conversational brief, announcements, her Kokoro voice
(bf_isabella). The north star is "walk in and just say what he wants."
All three routes below are ways of giving BRINA ears. They differ in
whose ears, whose cloud, and what it costs him when something breaks.

---

## The three routes, compared honestly

### Route A — Stock Alexa + the Bridge (Alexa triggers BRINA)

Alexa stays 100% stock. Two layers, both $0:

1. **Routines now** (Alexa app, ~10 min, no code): voice phrases that
   play Sonos content and have the Echo read the one manual lamp step
   out loud. Already specced in ALEXA.md, one per Room Mode.
2. **The Bridge later** (Phase 5, build #21 in BRINA.md): an Alexa
   skill (Smart Home Skill shape, so modes read as scenes — "Alexa,
   turn on Relax") backed by AWS Lambda free tier, reaching the BRINA
   server through a **Cloudflare Tunnel** (free). The skill calls the
   real server endpoints, so a voice phrase runs the real mode — same
   code path as a dashboard tap.

- **Effort:** routines = one short app session. The Bridge = a few
  build sessions in the project's normal rhythm (skill definition,
  Lambda, tunnel, one shared-secret check on the tunnel endpoint).
- **Cost:** $0. Developer account, Lambda free tier, Cloudflare
  Tunnel are all free.
- **Risk:** near zero to the devices — nothing is modified, everything
  is deletable. The one real risk is ours to engineer away: the server
  is LAN-open with no password **by his choice**, and a tunnel changes
  that math. The tunnel endpoint gets a shared-secret header check
  before it counts as safe. Never expose the server directly.
- **He gains:** the north star, mostly. "Alexa, turn on Relax" → BRINA
  runs the real mode and answers in Isabella's voice on the Sonos.
  Alexa keeps everything he uses daily: alarms, timers, questions,
  Drop In, routines. BRINA stays the brain and the voice; the Echo is
  ears and a trigger.
- **He loses:** nothing on either device. The honest limits: the wake
  word is "Alexa," every request rides Amazon's cloud (latency, and
  the privacy model is Amazon's), and there's no raw mic access. The
  Echo never becomes BRINA — it's a doorbell she answers.

### Route B — Unlock the Echo → local voice satellite

The two-step on his own board: #45 unlock + stock root (Alexa stays,
root shell alongside), then #46 convert to a local satellite (Alexa
is deleted). The satellite is the destination this route is judged by.

The unlock itself (amonet-biscuit v2.0.0, Fire OS 6 — his build
13121734532 = NS6574): micro-USB cable only, no opening the case, no
soldering. It wipes the device's data, Fire OS 6 must land on **both**
A/B slots, and the unlock blocks Amazon's update domains afterward.

- **Effort:** the highest of the three, by a lot. The unlock is one
  focused evening **if** it goes clean — plus standing up Home
  Assistant (a whole second platform; every satellite option needs
  its Assist pipeline as the brain), plus wiring HA to BRINA. That's
  the entire Phase 5 tail, not a step.
- **Cost:** $0 *if* the host is borrowed (see below). All software is
  free.
- **The host problem (his only computer is an Apple Silicon Mac):**
  ranked by the research — **1) borrowed Intel laptop** (Linux live
  USB, or v2's native Windows path; a complete dated success log
  exists; the documented, proven route). 2) Raspberry Pi, only if one
  is already in the house (native Linux, direct USB; use a powered
  hub). 3) Linux VM on the Mac — **not recommended** (the Dot changes
  USB identity repeatedly mid-flow; UTM warns it can't do proper
  hardware resets; mixed failure reports). 4) Linux live USB on the
  Mac itself — **physically impossible** (Apple Silicon cannot boot
  from USB storage). EchoMuse's *firebreak* wrapper claims native
  macOS support, but that is documented by EchoMuse only, with no
  independent macOS success report — a thing to try, never the plan.
- **Risk: real and documented.** If both A/B slots exhaust their boot
  attempts, the device bricks — **never power-cycle a Dot that won't
  boot**; stop and go to recovery (TWRP button combo; Preloader USBDL
  as second resort). amonet itself takes **no backups** (see the
  mandatory backup step in the Session 4 agenda). Satellite picks:
  **EchoLocal** is the current default for v2/Fire OS 6 (no extra
  controller, on-device wake word, installer ships a native Apple
  Silicon Mac binary, actively released). EchoMuse needs its own
  always-on controller + Home Assistant. hassmic keeps Amazon's mic
  processing but its author labels it "vibecoded, unaudited, your
  risk" — treat accordingly.
- **He gains:** the endgame shape (#47). No Amazon at all: local wake
  word (a "Brina" wake word is in reach via openWakeWord/microWakeWord
  models), local speech pipeline through HA, works with the internet
  down, buttons and light ring become usable events. And crucially,
  the architecture doesn't change: the satellite is only a *mic* —
  HA hands the intent to the BRINA server, and **BRINA still speaks
  through the Sonos in her own voice**.
- **He loses: all of Alexa.** Skills, routines, Drop In, calling,
  shopping, Amazon account services, and the alarms/routines setup he
  uses every day — replaced by whatever Home Assistant provides.
  Plus: no more updates, ever (the Dot 2 gets none from Amazon
  anyway — but rooted stock is pinned by design), and a nonzero
  chance the unit simply dies on the table.

### Route C — No integration: coordinated coexistence

Nothing is built and nothing is linked beyond what stock features
already do. The two devices split the room by convention:

- **Echo owns:** alarms, timers, reminders, quick questions, weather
  at speed, Drop In, lists.
- **Sonos/BRINA owns:** music, modes, the brief, announcements,
  arrival greeting, rain.
- **Two free force-multipliers from the research:**
  1. **Sonos Voice Control (Classic) ON the Sonos itself** — Sonos's
     own docs confirm SVC and Alexa run on the same speaker at the
     same time. "Hey Sonos" gives on-device music control plus the
     grouping/moving commands Alexa is worst at ("move the music to
     the bedroom"), processed locally, nothing leaves the speaker.
     **Do not opt into the "27voice" tier** — it's the cloud version
     of the same feature and cuts against the whole direction.
  2. **Alexa app Sonos link + default speaker** — set the Dot's
     default speaker to the Sonos once, and "Alexa, play…" lands on
     the good speaker automatically. Routines (Route A's layer 1)
     live here too — they need no skill and no server.
- **Effort:** one evening of app setup, ~30–60 minutes total.
- **Cost / risk:** $0 / none. Fully reversible, works this week.
- **He gains:** a room that already feels like one system for the
  80% case, and — this matters — the routines written here *define
  the behaviour* the Bridge later replaces piece by piece (ALEXA.md's
  own sequencing).
- **He loses / the limit:** no true "say it and BRINA does it." A
  routine is Amazon performing an approximation of a mode, not the
  server running it — no Room Log entry, no checklist push, none of
  BRINA's judgement. And there are two voices in the room (Alexa's on
  the Echo, Isabella on the Sonos) with a wake-word split he has to
  keep straight.

### Side by side

| | A — Bridge | B — Unlock → satellite | C — Coexist |
|---|---|---|---|
| Cost | $0 | $0 (borrowed host) | $0 |
| Effort | Routines: minutes. Bridge: a few sessions | Highest — unlock evening + Home Assistant + wiring | One short evening |
| Device risk | None | **Documented permanent-brick risk**; data wipe | None |
| Alexa survives | Yes, fully | **No — deleted by design** | Yes, fully |
| BRINA by voice | Yes — real modes, her voice replies | Yes — local, custom wake word possible | No — routines approximate modes |
| Works with internet down | No (Amazon cloud) | Yes | Partly (SVC + BRINA local; Alexa no) |
| New platform to run | Lambda + tunnel (small) | **Home Assistant (a second brain to maintain)** | None |
| Reversible | Delete the skill | Only via escrowed backups / TWRP reflash | Nothing to reverse |

---

## Recommendation

**C now, A next, B last — in that order, on purpose.**

1. **Route C is this week's work.** It's Phase 2's "Speaker Gets
   Ears" anyway, it costs an evening of app setup, and it makes the
   room feel unified while Phase 1 finishes closing. Nothing spent,
   nothing risked.
2. **Route A (the Bridge) is the north-star route.** It delivers the
   actual experience he described — walk in, say it, BRINA does it
   and answers in her own voice — with zero device risk and Alexa's
   daily usefulness intact. It's already build #21 in his own
   dependency order.
3. **Route B stays on the board as the endgame (#45 → #46 → #47),
   and not before its prerequisites are true:** the Bridge has
   proven which voice commands he actually uses daily; the Home
   Assistant decision has been made deliberately, as its own
   project; and a borrowed Intel laptop is physically lined up.
   Trading a working daily tool for an experiment on a 2016 device
   — documented brick risk, unaudited tooling in places — is a bad
   *next* step and a great Phase 5 one.

The sequencing point that settles it: **A is B's rehearsal.** In both
routes the Echo ends up as ears-only while BRINA thinks and speaks
through the Sonos. Route A proves that shape with Amazon's cloud as
the ears; Route B later swaps the ears for local ones and *nothing
else in the room changes*. There's no version of B that A makes
harder.

---

## Session 4 — the decision sit-down (agenda)

Purpose: decide the Echo's route with full information. Per
HARDWARE.md's rule, **nothing is unlocked or modified in Session 4
itself** — if the unlock ever runs, it's its own session (#45) with
its own checklist. Session 4's hands-on parts are all stock,
reversible, and double as Phase 2's Speaker Gets Ears build.

**Before the session (prep):**
- Read this plan.
- Confirm the Dot's software version in the Alexa app (expected
  13121734532 = Fire OS NS6574) and that it boots and behaves
  normally.
- Ask around: who can lend an Intel laptop for an evening? (Needed
  only if Route B stays live — knowing the answer is free.)
- Note whether any Raspberry Pi already exists in the house.

**Decisions he has to make:**
- **D1 — Route pick for the next phase:** C-now + Bridge next
  (recommended), or jump straight to the unlock track.
- **D2 — If Bridge: the invocation shape.** Smart Home Skill scenes
  ("Alexa, turn on Relax" — no skill name to say out loud) vs custom
  skill ("Alexa, ask BRINA…") vs routines-only for a while longer.
- **D3 — Tunnel + access rule.** Cloudflare Tunnel for the Bridge,
  with a shared-secret check on anything the tunnel exposes. The
  server stays no-password on the LAN (his standing call); the
  tunnel does not inherit that.
- **D4 — If the unlock stays on the table: the payload.** #45 stock
  root first (Alexa stays) as the lower-commitment step, or straight
  to #46 satellite (Alexa goes)? And the satellite pick — EchoLocal
  is the documented default for his Fire OS 6 / v2 position.
- **D5 — Home Assistant: yes / no / not yet.** Mandatory for Route
  B's satellite; a platform commitment of its own either way. (It's
  also the unlock-independent question — HA could join the stack
  for other reasons, but that's a separate decision, not a rider.)
- **D6 — The backup standard (non-negotiable, applies the moment
  any unlock is scheduled).** See the backup block below.

**Live tests to run in the session (all stock, $0, reversible):**
- **T1 — Sonos Voice Control:** enable Classic SVC on the One
  (27voice stays OFF). In the room: "Hey Sonos" — play, pause,
  volume, and a move/group command. Judge the feel.
- **T2 — Default speaker:** link Sonos in the Alexa app, set the
  Dot's default speaker to the Sonos. "Alexa, play [a playlist]" —
  confirm it lands on the Sonos, not the Dot.
- **T3 — Two routines live:** build "start my day" and "good night"
  from ALEXA.md and run both standing in the room. Check the Echo's
  spoken checklist lines — do they sound like help or like nagging?
- **T4 — Interplay check:** start music the Alexa way, then fire a
  BRINA announcement over it from the dashboard. Her pipeline should
  duck it and hand it back (the restore behaviour already proven on
  BRINA-started music — verify it for Alexa-started music too).
- **T5 — The three-wake-word trial:** for the length of the session,
  actually live the split — "Alexa" for questions/alarms, "Hey
  Sonos" for music control, dashboard for real modes. Annoying or
  natural? This lived feel is the single best input to D1.

**The mandatory backup step (before ANY unlock, no exceptions):**
amonet itself takes no backups — so the chosen flow must be one that
escrows, or the session doesn't start:
1. Use a flow with a backup step: the EchoMuse wizard (saves the
   original boot image before writing anything; restore from TWRP
   takes ~10 seconds) or a TECHO5-style installer (backs up every
   boot-critical partition and verifies each copy). EchoLocal alone
   does **not** escrow — if it's the pick, the stock firmware file
   *is* the safety net and must be in hand first.
2. Save the backup images **off the device**: on the Mac, plus a
   second copy elsewhere. A backup that lives only on the Dot is
   not a backup.
3. Download the stock Fire OS 6 `.bin` before the session and
   **verify its MD5** — a truncated download flashed to both slots
   is the one mistake TWRP cannot protect against.
4. The A/B rule, said out loud before anything is plugged in: Fire
   OS 6 goes on **both** slots, and **a Dot that won't boot never
   gets power-cycled** — stop, TWRP (Volume Up while applying power
   on v2), Preloader USBDL second. Boot attempts are a budget;
   don't spend them on hope.

---

## One cohesive room — both devices, one system

Each concept names who hears, who speaks, who plays. All of them
work on stock hardware (Route C/A) unless flagged.

1. **Start My Day — the alarm clock and the radio host.**
   *Moment: 7:00, waking.* The **Echo hears** nothing — it *owns the
   alarm* (alarms are Alexa's job; Alexa can't set Sonos alarms, SVC
   is the wrong tool here). Alarm dismissed → the day starts:
   **BRINA speaks** the conversational brief on the **Sonos**
   (weather, his teams, tech, the money line — already built, in
   Isabella's voice, the rich version), while the Echo stays
   available for shouted quick questions from the bathroom. Then the
   morning playlist on the Sonos. *Echo = alarm clock, Sonos = the
   voice he actually listens to over coffee.* Works today via
   routine (alarm-dismissed trigger); the Bridge later makes the
   brief the server's real one instead of a routine approximation.

2. **Relax surround — his parked idea, with the physics stated.**
   *Moment: evening, Relax mode.* True synchronised playback between
   an Echo and a Sonos does not exist — different ecosystems, no
   shared clock; the same song on both would drift into an echo.
   What works: **different layers per device.** The **Sonos plays**
   the Relax playlist (the music, BRINA's mode, shuffled). The
   **Echo plays** a quiet ambient texture underneath — rain or room
   tone from an Alexa ambience skill, low volume, no beat to clash.
   Two unsynced *different* sounds read as a room filled with sound;
   that's the surround feel, honestly built. **BRINA speaks** mode
   lines on the Sonos only. Works on stock today.
   *Flag — needs the unlock:* after #46, the satellite can join
   Music Assistant multiroom (hassmic lists it) and play in a real
   group — that's the only version of this idea with true sync, and
   it's a Phase 5 artifact, not a plan input.

3. **Work mode — one talks, one guards the quiet.**
   *Moment: work hours, Work mode.* "I'm working" → **BRINA speaks**
   the mode line and starts the deep-coding playlist at 10 on the
   **Sonos**. The **Echo hears** and goes Do Not Disturb — no Alexa
   interruptions for the block — and becomes the timer surface:
   "Alexa, 45-minute timer" hands-free, mid-flow, no phone. Meeting
   Warnings (already on the board) fire as BRINA announcements that
   duck the Sonos; the Echo stays silent unless he set a timer.
   *Division: Sonos = focus, Echo = clock.*

4. **Video call rescue.**
   *Moment: 30 seconds before a call, from his chair.* He says
   "Alexa, video call" — the **Echo hears** it (its mic is the one
   that catches a spoken command without him reaching for anything),
   the routine **pauses the Sonos** and the **Echo speaks** the one
   manual line: "Tall lamp on. Everything else off." Already specced
   in ALEXA.md. Bridge version: the phrase runs a real server-side
   pause instead of the routine's approximation.

5. **Good Night — the handoff.**
   *Moment: bedtime.* One phrase, two devices, each doing the half
   only it can do: the **Echo** sets tomorrow's 7:00 alarm and turns
   on its own Do Not Disturb (alarm-setting is Alexa-only territory),
   then **speaks** the walk-around line ("All lamps off") and goes
   quiet for the night. The **Sonos plays BRINA's own rain** — her
   synthesized loop with the 15→4 fade over 30 minutes, not a
   streaming skill — started by her Sleep line in Isabella's voice.
   *The last instruction of the day comes from the Echo; the last
   sound of the day is BRINA's.* Works on stock via routine today;
   the Bridge swaps the Sonos half to the real Sleep mode.

6. **Arrival — she greets, it waits.**
   *Moment: walking in.* Arrival Detection (built, verified Nov 3)
   fires on his phone joining the LAN: **BRINA speaks** the greeting
   on the **Sonos** and starts the Relax queue if the speaker is
   idle. The **Echo's** job starts after: hands full of groceries,
   he fires quick voice errands at it — timers, questions, "add
   milk to the list" — while the music plays on the good speaker and
   he never touches the dashboard. With the Bridge, the same doorway
   moment gains "Alexa, turn on Movie Mode" straight into a real
   mode. *Sonos = the welcome, Echo = the errand runner.*

7. **Workout — the coach and the clock.**
   *Moment: Workout mode.* The **Sonos plays** the rap playlist at
   35 and **BRINA speaks** the mode line. The **Echo hears** across
   the room, mid-set, hands nowhere near a phone: "Alexa, 40-second
   timer," round after round — timers are stock Alexa's best trick.
   When the parked Fitness Coach build lands (Phase 4 territory),
   BRINA calls the sets on the Sonos while the Echo's timers mark
   the rounds: *her voice coaches, its beeps keep time.*

8. **The stop button rule — etiquette that makes it feel like one
   system.** *Moment: any announcement, any time.* If BRINA is
   speaking or playing and he wants it stopped, the command is
   **"Hey Sonos, stop"** — SVC is on the speaker itself, on-device,
   instant; no shouting at the wrong assistant. If he wants a fact,
   the command is **"Alexa, …"** — the Echo answers without ever
   touching the music pipeline. Wake words become job titles:
   *Alexa = questions and clocks, Hey Sonos = hands on the music,
   BRINA = the one who talks to him.* This convention costs nothing,
   needs no build, and it's what makes two assistants feel like one
   room instead of two gadgets arguing.

---

## House rules that ride along (all routes)

- Leave the Sonos network toggles at defaults (UPnP ON,
  Authentication OFF) — BRINA's local control depends on them.
- Keep the Sonos firmware updated; do not opt into 27voice.
- The server is never exposed to the internet directly — tunnel
  only, with the D3 secret check.
- Serials/PINs from his photos stay out of every doc and message.
- $0 stands: every route above was checked against it.
