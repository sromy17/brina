# BRINA — Next Session Guide: Mock-Lights Cleanup + Morning Brief (headline build)

Prepared Nov 3, 2026 (evening), after Voice Cast and Modes Go Live both landed,
then revised the same evening for Shravan's restructure call. Unnumbered on
purpose — this is not Session 4 (the Echo decision stays Session 4).

State when this was revised:
- ✅ Voice Cast — Kokoro `bf_isabella` (British) through the Sonos announce pipeline, "Shra Vahn" verified in-room
- ✅ Modes Go Live — real-mode server, Evening activated from the dashboard, checklist worked, room verified by feel
- 🔀 RESTRUCTURE (his call, Nov 3 evening): the 11 modes were clutter that creates work — slimmed to **4 modes: Work, Relax, Sleep, Off** (room_modes v3)
- 🅿️ Room Log v1 PARKED — no felt value now; it only feeds future Adaptive Suggestions. Do not build it until that changes.
- ⭐ New headline build: **the Morning Brief** (Part 2 below)
- His design test for every build from now on: **"assistance, not more work for me."**
- Wart still open: mock demo light cards render in real mode (Part 1)

---

## Part 1 — Kill the mock lights in real mode (~10 min)

**Why they appear:** `app/main.py` → `build_adapters()` starts with
`adapters = {"mock": MockAdapter()}` and the comment "Mock is always available."
So even with `ADAPTER_MODE=real`, the dashboard lists the mock seed devices from
`app/adapters/mock.py` — including "Kitchen Ceiling", a device that does not exist.
That's also why the header badge reads `real mode · mock, sonos, kasa`.

**The fix (one decision, small change):** in real mode, don't register the
MockAdapter at all. Mock mode keeps it — it's still how the UI/tests run with
zero hardware. Real mode should only ever show real adapters (sonos, kasa).

**Verify:** restart with `ADAPTER_MODE=real uvicorn app.main:app --port 8000`,
open localhost:8000 —
- header badge should read `real mode · sonos, kasa` (no `mock`)
- no Lights cards for devices he doesn't own
- the Bedroom Sonos card still shows its real live volume
- activate **Relax** (the v3 successor to Evening): mode steps + the manual
  lamp checklist still work — the lamps were never the mock cards; they live
  inside the modes as honest manual steps, and that stays exactly as-is

## Part 2 — The Morning Brief (headline build)

**What it is:** BRINA announces his day, out loud, in her real voice —
through the Sonos announce pipeline that already exists and is verified.
No new hardware, no new voice work. This is the first build that is pure
assistance: he does nothing, the room tells him what today holds.

**The brief, in speaking order:**
1. Greeting + date + one-line weather for Durham/RTP (high, rain yes/no —
   the only two facts that change what he wears/drives)
2. His Google Calendar for today — event names + times, in order
   (his calendar only; the surprise Dec 18–21 trip stays off the shared
   S² calendar and out of the brief until he says otherwise)
3. Knicks and/or Chelsea fixtures today — opponent + kickoff/tip time,
   only on days they actually play; silence on off days

**Design law applied:**
- Triggered, never forced: it runs when he asks (dashboard button / mode)
  or as the spoken last step of a wake routine he started — schedule
  *suggests*, per the standing rule. No 7 AM ambush announcements.
- Short by design: ~30 seconds spoken. If the calendar is empty, she says
  so in one line and stops. Assistance, not a podcast.
- Data sources to verify at build time (not assumed): Google Calendar
  access from the Mac, a no-key weather source (e.g. Open-Meteo), and a
  fixtures source for NBA + Premier League. Pick whichever verifies
  cleanest in-session; the brief's shape doesn't depend on the choice.
- The wake ramp in `app/sonos_programs.py` already climbs volume over
  ~10 min — the brief is designed to land at the top of that ramp.

**Verify:** run it once on demand from the dashboard. Pass = she speaks
today's real calendar (not sample data), the real Durham weather, and a
fixture line only if a team actually plays today — with "Shra Vahn" right.

## Parked / later (unchanged otherwise)

- 🅿️ Room Log v1 — parked by his call Nov 3. Spec removed from this guide
  on purpose; revisit only if Adaptive Suggestions gets un-parked.
- Phase 1 leftovers, only if they pass the "assistance, not more work"
  test: Dashboard Grid, Rain On Demand, Coded Alarms, Second Mouth.
- Phase 2 starts with Speaker Gets Ears (guides/VOICE-SETUP.md covers the
  Sonos-app half; its Samantha half is obsolete — BRINA's voice is Kokoro).
- Presence-driven lights remain impossible at $0 (manual lamps) — Sonos/Mac
  presence reactions are the honest buildable form.
