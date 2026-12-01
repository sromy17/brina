# Roadmap — Hero Builds (brainstormed Nov 3, 2026)

His direction, his words: "a real Tony Stark vibe" — the room
should feel *aware*, respond before buttons, and report back like
a lab assistant. Everything below is $0, uses only the Mac, the
Sonos One (Gen 2), the Echo Dot 2, and the iPhone, and is honest
about which part is real engineering vs. presentation.

The architecture that makes all of it possible (already proven in
Sessions 1–3): Echo = ears, Sonos = voice/music, Mac = brain,
iPhone = presence token.

## Hero builds
1. **Morning Protocol** — staged wake, not an alarm: rain fades,
   music ramps (Wake Ramp), then a spoken briefing (weather, first
   calendar item, one headline number) in the house voice, blinds
   as a cued manual step. Mac orchestrates; suggestion-first law
   still holds (it offers, he confirms or it runs only where he
   has pre-approved).
2. **Gesture Control** — Mac camera + local hand tracking
   (MediaPipe-class, free, on-device): open palm = pause, hand up
   / down = volume, swipe = skip. No buttons, no voice. Also
   doubles as the camera pipeline for lamp verification.
3. **Sentinel (away mode)** — arm when he leaves: Mac camera motion
   detection + room log; if motion fires while armed, Sonos plays
   a warning announcement, the Mac records a clip and sends him an
   iMessage (Messages on the Mac can send via AppleScript). All
   detection local; nothing streams anywhere.
4. **Workshop HUD** — the Room Dashboard goes live: SoCo event
   subscriptions mean the speaker *pushes* state changes, so the
   dashboard reacts the instant a track/volume changes; add the
   room log (SQLite) timeline, mode suggestions with their
   accept/skip history, and lamp-verification tiles. Full-screen
   on the idle Mac = ambient lab display.
5. **The Bridge (voice in)** — Alexa skill + free Cloudflare
   tunnel to the Mac server: "Alexa, ask Home Control for movie
   mode" runs his modes; Sonos confirms aloud in the house voice.
   Voice input, his code executes, speaker reports back.
6. **Sleep Protocol** — one trigger: Sleep Fade actually executes
   (30-min rain fade), a low `Whisper` voice (a real macOS voice)
   reads the wind-down checklist, Echo alarm set as backup,
   morning debrief line in the next briefing ("rain played 6h 40m").
7. **Rep Counter** — camera pose tracking counts push-up/plank
   reps (ACL-safe, upper body only, PT rules win), announcements
   count over music and call rest periods. Same camera stack as
   Gesture Control — build once, use twice.
8. **Presence Fusion** — iPhone Wi-Fi join + Bluetooth proximity
   + Mac activity (lid/keyboard) fused into one room state:
   Away / Home / At Desk / In Bed. Modes key off the fused state,
   and announcements route to the right "mouth" (Sonos, Echo,
   Mac) for where he is.

## Sequencing logic
Camera stack (2) unlocks 3 and 7. Presence (8) upgrades 1 and 6.
The Bridge (5) is independent and is the Session 4A path if the
Echo stays stock. The HUD (4) grows continuously alongside
everything else — every build logs into it.
