# 50 Builds, Ranked Easiest to Hardest (Nov 3, 2026)

Constraints baked into every line: $0, only the Mac + Sonos One
(Gen 2) + Echo Dot 2 + iPhone he already owns, rental-safe (no
mains wiring, no wall-switch work), suggest-don't-force schedule
law, per-lamp control law. Ratings: Difficulty / Cool, 1–5.
Sessions 1–3 (verify, Sonos control, announcements) are DONE and
are the foundation under all of these.

## Tier 1 — Minutes to one short session
1. House Voice Pick — test Samantha vs Albert vs others, crown the
   room's voice. D1 C2
2. Say Anything — a one-word command that makes the Sonos speak any
   text you type. D1 C3
3. Volume Presets — work / movie / sleep volumes as single commands.
   D1 C2
4. Sleep Timer — native Sonos sleep timer from the terminal. D1 C2
5. Coded Alarms — set/manage Sonos alarms from code, not the app.
   D1 C2
6. EQ Presets — bass/treble/loudness profiles per mode via code.
   D1 C2
7. Crossfade Switch — crossfade on/off for music sessions. D1 C1
8. Speaker Gets Ears — enable Alexa + "Hey Sonos" on the One itself
   (app setup, no code). D1 C4
9. Echo Routines Pack — wake / goodnight / leaving routines from
   the ALEXA.md playbook. D1 C3
10. Rain On Demand — your sleep rain, any time, one command. D1 C3
11. Second Mouth — the Mac speaks at the desk via `say` while the
    Sonos covers the room. D1 C2
12. Phone Remote — iPhone Shortcuts buttons that call the Mac
    server (modes from your pocket, at home). D2 C4

## Tier 2 — One session each
13. Modes Go Live — the web server runs at home; Room Modes execute
    their Sonos steps end-to-end. D2 C4
14. Sleep Fade Executor — the 30-minute rain fade actually runs.
    D2 C4
15. Wake Ramp Executor — morning volume climb with a light cue.
    D2 C3
16. Focus Coach — Pomodoro blocks announced over your music. D2 C3
17. Meeting Warnings — "standup in 5 minutes" spoken automatically.
    D2 C4
18. Rest Timer Coach — workout sets/rests counted aloud. D2 C3
19. Arrival Detection — iPhone Shortcut on home-Wi-Fi join pings
    the Mac; welcome sequence fires. D2 C5
20. Departure Wind-Down — leaving triggers the shutdown checklist.
    D2 C3
21. Movie Mode, Full — volume/EQ, spoken lamp checklist, lights
    (manual) down in sequence. D2 C4
22. Guest Mode — Sabrina's here: playlist + welcome announcement +
    the good settings. D2 C3
23. Room Log v1 — every command and mode logged to SQLite with
    timestamps. D2 C3
24. Dashboard Grid — big-button mode board with live state. D2 C3
25. Voice Cast — Samantha by day, Whisper voice for sleep mode.
    D2 C3

## Tier 3 — A solid evening each
26. Morning Protocol — weather (free API) + Mac Calendar + one
    headline number, composed and spoken as a briefing. D3 C5
27. Live HUD — Sonos event subscriptions push state changes to the
    dashboard in real time. D3 C5
28. Lamp Verification — Mac camera checks lamp brightness in fixed
    regions; dashboard shows TRUE lamp state. D3 C4
29. Presence Fusion v1 — Wi-Fi + Mac activity + time windows fused
    into Away / Home / Desk / Bed states. D3 C4
30. The Bridge — Alexa skill + Cloudflare tunnel: voice runs your
    modes, Sonos confirms aloud. D3 C5
31. Spoken Bridge — Mac plays a generated "Alexa, ..." command the
    Dot obeys; zero skill, pure mischief. D3 C4
32. Always-On Brain — background service (launchd) runs fades,
    schedules, and announcements with no terminal open. D3 C4
33. Weekly Lab Report — the log summarized back: modes accepted,
    overrides, sleep totals. D3 C3
34. Wake To Music — alarms bound to real playlists via the Sonos
    music-service URIs. D3 C3
35. House Intercom — announcements routed to Echo/Sonos/Mac by
    where you are. D3 C3

## Tier 4 — Weekend builds
36. Gesture Control v1 — palm = pause, hand up/down = volume
    (local hand tracking). D4 C5
37. Gesture Control v2 — swipes skip, pinch sets volume, two hands
    trigger Movie Mode. D4 C5
38. Rep Counter — camera pose tracking counts push-ups/planks
    (ACL-safe), coach announces counts. D4 C4
39. Sentinel v1 — camera motion detection + clip recording + local
    alert while you're out. D4 C5
40. Sentinel v2 — iMessage alert with the clip, arm/disarm by
    presence. D4 C5
41. Desk Presence — nobody at the desk for a while: music pauses
    itself (face *detection* only, never recognition). D4 C4
42. Adaptive Suggestions — the log teaches the suggestion windows;
    the room's timing learns your Fridays. D4 C4
43. Voice Journal — dictate thoughts; transcribed locally on the
    Mac (offline speech-to-text) into project notes. D4 C3
44. Focus Guardian — during focus blocks only VIP announcements
    break through. D4 C3

## Tier 5 — The deep end (Session 4 territory)
45. Echo Unlock, Stock Root — amonet v2 route, Alexa stays;
    needs a borrowed Intel laptop. D5 C4
46. Local Voice Satellite — EchoMuse/EchoLocal conversion: Alexa
    deleted, Home Assistant brain. D5 C5
47. Fully Local Assistant — Mac wake-word + offline STT + your
    server as the brain + Sonos as the mouth. No Amazon anywhere.
    D5 C5
48. Townhouse Expansion Design — the future house planned now:
    switches, sensors, second speaker, budget tiers. D3 C4
49. Multi-Room Choreography — grouping and hand-off between
    speakers (townhouse era hardware). D4 C4
50. The Full Protocol — capstone: presence + schedule + voice in
    and out + gestures + live HUD + a log that learns, running as
    one always-on system. D5 C5
