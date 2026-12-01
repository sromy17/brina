# Session 1 — Verify (READ-ONLY: nothing changes on any device)

Goal: two version numbers. That is all. They decide which options in
Session 4 are actually available, because the Echo unlock research is
firmware-specific, and the Sonos needs to be confirmed on the current
(S2) system with current firmware (the security research against this
speaker model was patched — current firmware is what closes it).

## Do NOT do any of these in this session
- Do not factory-reset either device.
- Do not start any unlock, recovery, or developer procedure.
- Do not unplug the Dot's micro-USB and plug it into a computer yet.
- Do not post photos showing serial numbers or the Sonos PIN anywhere
  public. (In this chat is fine.)

## Part A — Echo Dot software version (about 1 minute)
1. Open the **Alexa app** on your phone.
2. Tap **Devices** (bottom), then **Echo & Alexa**.
3. Tap your Dot in the list.
4. Tap the **gear icon** (top right) to open Device Settings.
5. Scroll to the bottom, tap **About**.
6. Find **Device Software Version** — it is a long number.
7. Send me: that number, typed or a screenshot with the serial
   number cropped/covered. Serial stays private; the software
   version is what I need.

What it means (so the number is not just a number): the community
unlock thread for this exact model (RS03QR) names a specific Fire OS
build as its reference target. Your number tells us whether your Dot
sits on, before, or after that build — which changes what Session 4
can offer. No judgement until the number is in.

## Part B — Sonos system version (about 1 minute)
1. Open the **Sonos app**.
2. Open **Settings** (gear), then find **About My System**
   (under System / Manage in newer app versions).
3. Confirm the speaker reads **One (Gen 2)**.
4. Find **Version** (the Sonos OS / app build) and whether it says
   the system is up to date. If the app offers an update for the
   speaker, **take it** — for the Sonos, current firmware is the
   security fix, and nothing in our plan needs old Sonos firmware.
5. Send me: the Version line, typed (no serial, no PIN).

## Done when
Both version numbers are reported. Session 2 (Sonos control from
the Mac, on your home Wi-Fi) gets scheduled from there — nothing
else happens in Session 1.

## RESULTS — completed Nov 3, 2026

**Sonos: PASS, exactly as needed.**
- App confirms: One (Gen 2), room name **"Bedroom"**, system **S2**
- Speaker build **97.2-81220** (current S2 generation), hardware
  version 1.26.1.9-1.2, connection WiFi
- Speaker IP observed on his network: 10.5.1.247 (DHCP — can change;
  Session 2 discovery should find it again at whatever IP it holds)
- Serial number / Sonos ID / Controller ID appeared in his
  screenshot and were **not recorded** anywhere.

**Echo: number received, interpretation deliberately careful.**
- Device Software Version as reported: **0013121734532**
  (= 13121734532 without the leading zeros).
- That build number is an Alexa OS build shared across models (the
  same number appears in a Dot Gen 4 owner's report), so the model
  identity rests on the RS03QR base label — which we have.
- Amazon's own published "latest version" lists are inconsistent
  between crawls, so they are not a reliable yardstick here.
- **CORRECTION (Nov 3 verification research, primary sources):**
  the number maps at filename level — 13121734532 = the Fire OS
  **NS6574 (6.5.7.4)** update package for this model; 13222530692
  is the next build, 6574.1. The EchoMuse FAQ's "update first"
  story is real but **superseded**: the older unlock scripts only
  recognised one bootloader build and refused his; the newer
  wrapper (firebreak) handles every known bootloader build, so
  **no Amazon update is needed before an unlock**. amonet now has
  two generations: v1.1.0 (Fire OS 5 route) and v2.0.0 (Sep 2026,
  Fire OS 6 route — his OS generation — adds a Windows path and a
  documented recovery mode). Full detail: HARDWARE.md addendum.
- **Decision stands: leave the Echo's software exactly as it is**
  until Session 4 — not because an update is required or harmful,
  but because nothing in Sessions 2–3 needs the Echo, and Session 4
  now starts from verified facts instead of guesses.
