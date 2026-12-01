# Hardware — Identified From His Photos (Nov 3, 2026)

Serial numbers and PINs appear in his photos. They are **never**
written into this project, memory, or messages. Keep them out of
public posts and screenshots shared beyond this project.

## Sonos — **Sonos One (Gen 2)**, model S18, black
Evidence: top/side photos (One form factor, capacitive controls,
microphone holes on top) and the base label reading "One / Gen 2".

What this model means for the project:
- Fully supported by SoCo / the local interface used in this app:
  discovery, play/pause, volume, queue, grouping, EQ, alarms, events.
- **It has its own microphone and voice control built in.** It can run
  **Sonos Voice Control** ("Hey Sonos" — on-device, music controls
  only) and/or Alexa. Plan: Sonos Voice Control on the speaker for
  music, Alexa on the Dot for everything else — two wake words,
  no conflicts, music commands never leave the device for SVC.
- **AirPlay 2** is supported: the Mac / iPhone can send any audio to it.
- It is also one of the models named in professional security
  research (NCC Group 2024, kernel exploit — **patched**; and an
  older opening-the-device DMA research route). Conclusion stays:
  **keep its firmware updated, do not open it, do not chase root.**
  Root on this speaker buys nothing usable.
- S2-compatible. Confirm the app reports it on the S2 system in
  Session 1.

## Alexa — **Amazon Echo Dot (2nd Generation, 2016)**, model RS03QR
Evidence: puck form with +/− and microphone-off buttons and side
"amazon" wordmark; base label model number RS03QR. Internal
codename for this model in the research: **"biscuit"**.

Why this specific model matters (from the Nov 3 research):
- It is the **single most accessible device** in the entire Echo
  root landscape: the maintained unlock for this model works over
  its **micro-USB cable only — no opening the case, no soldering** —
  and the community thread for it includes unbrick/recovery.
- Newer Dots/Echos (4/5 and current models) have **no** public
  unlock. His happens to be the old one that does.
- Unlocking is **not free of consequences** (full list in Session 4 —
  the decision session): it wipes the device's data, it changes its
  update behaviour, there is a documented permanent-brick failure
  mode if slot rules are broken, and the local-assistant route
  (hassmic) **removes Alexa** and turns the Dot into a local voice
  satellite instead.
- **Nothing is unlocked or modified until Session 4's decision.**
  Sessions 1–3 are read-only / use the stock devices only.

## Addendum — verification research (Nov 3, 2026, primary sources)

Echo firmware mapping (filename-level): his software version
13121734532 = Fire OS **NS6574 (6.5.7.4)** for biscuit_puffin;
13222530692 = the following build (6574.1). Amazon publishes no
official mapping.

Unlock generations (amonet-biscuit, R0rt1z2):
- **v1.1.0** — Fire OS 5 route only. Linux-only scripts; modifies
  the partition table; wipes userdata; documented path includes
  updating first, then downgrading via sideloaded Fire OS 5.
- **v2.0.0** (Sep 10, 2026) — Fire OS 6 route only (his OS).
  Partition table NOT modified; recovery (TWRP) included; adds a
  native-Windows path and a Preloader USBDL recovery. Fire OS 6
  must be on BOTH A/B slots. A v2.0.1 is mentioned downstream but
  not confirmed from the original post.
- The old "must update to latest first" rule came from the unlock
  scripts recognising only one bootloader build; EchoMuse's
  firebreak wrapper sends the right image for every known build,
  removing that requirement. Firebreak claims native macOS
  support — documented only by EchoMuse, **no independent macOS
  success report found**.
- A/B brick rule (from the OP): if both slots exhaust their boot
  attempts the device bricks — **stop power-cycling a Dot that
  will not boot**; recovery paths exist (button-combo TWRP; v2's
  Preloader USBDL).

Host computer ranking for any future unlock (his only machine is
an Apple Silicon Mac):
1. **Borrowed Intel laptop** — a Linux live USB is the original
   documented requirement, and the same machine can run the v2
   native-Windows path (a complete dated success log exists).
2. **Raspberry Pi** — native Linux, direct USB; amonet-family
   reports favour it; no biscuit-specific report; mind USB power.
3. **Linux VM on his Mac — NOT recommended** (USB device changes
   identity several times mid-flow; VM capture warnings; mixed
   failure reports).
4. **Linux live USB on Apple Silicon — physically impossible**
   (Asahi project: Apple Silicon cannot boot from USB storage).

Backups: amonet itself documents **none** — this is the sharpest
risk difference between flows. EchoMuse's wizard saves the
original boot image before writing anything (fast restore from
recovery); TECHO5's installer backs up every boot-critical
partition. EchoLocal's installer does not escrow (keep the stock
update file + recovery instead). Any Session 4 flow chosen here
must be one with a backup step — project rule.

Local-assistant outcomes (all of them **delete Alexa entirely**
and make the Dot a Home Assistant voice satellite): EchoMuse
(replaces the OS or keeps rooted Fire OS 5; needs a separate
always-on controller + Home Assistant — not standalone),
EchoLocal (Fire OS 6 route; no controller; on-device wake word;
ships a Mac-built installer), hassmic (keeps Fire OS 6 mic
processing; author labels it unaudited — treat accordingly).

Sonos additions from the same research:
- **Sonos Voice Control + Alexa on the same speaker: officially
  yes** (Sonos's own setup wording). Classic SVC is fully
  on-device ("no audio is saved, transmitted, or sent to the
  cloud") and uniquely does grouping/moving music by voice.
- **Warning:** the new opt-in "27voice" early-access tier is a
  cloud AI that transmits recordings/transcripts — the opposite
  of Classic's privacy model. Do not opt in.
- Speaker build 97.2 (Sonos 27.1) was superseded by 27.3 on
  Nov 3, 2026 — updating the speaker when convenient stays the
  house rule.
- Network toggles from the 85.0 release default to UPnP ON /
  Authentication OFF, which is what local control (SoCo) needs —
  leave them at defaults.

## The plan in one paragraph
Identify (Session 1, read-only) → control the Sonos properly from
the Mac and learn discovery (Session 2) → announcements live
(Session 3) → **then** decide the Echo's future with full
information (Session 4): A) keep it stock and add an Alexa skill,
B) unlock and root the stock system (Alexa stays), or C) convert it
to a fully local voice satellite (Alexa goes). No step is taken
before he understands and approves the step before it.
