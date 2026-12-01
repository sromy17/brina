# Maximising the Sonos — from "rain machine" to room audio system

Today: rain noises at sleep. That's about 5% of what this speaker does.
Here's the rest of its day, mapped to his actual schedule. Everything
here is free and works through (a) the Sonos app, (b) Alexa routines,
or (c) this project's code (`soco` — play/pause/volume/programs).

## The day, on Sonos

| When | Use | How |
|---|---|---|
| 7:00 wake | **Wake ramp** — playlist starts near-silent, climbs over 10 min | Code program `wake_ramp`, or a Sonos Alarm with a gentle volume |
| Morning workout | Workout playlist at real volume — it's a speaker, use it like one | Voice: "Alexa, play workout music on [Sonos name]" |
| Shower | Music/podcast while showering — steam beats silence | Start it before, it fills the room/bathroom doorway fine |
| Desk start (WFH) | Focus / lo-fi at low volume (18) — background, not the event | Desk Start mode in this app |
| Calls | Auto-pause — music under a Zoom call is a rookie tell | Video Call mode pauses it; Alexa: "pause" |
| 5pm post-work | Off while out/at gym — don't play to an empty room | After Work mode |
| Dinner / chill 7-8 | Dinner/chill playlist at 28 — this is its social job | Evening mode; also what guests hear |
| Night desk / bed | Low chill at 20 — present but under conversation/thought | Night modes |
| Movie | The movie's audio bed / soundtrack at 45 (if watching on the Mac, route Mac audio or play the score) | Movie mode |
| 12-12:30 sleep | **Rain, with a fade-out** — starts 20, fades over 30 min, pauses itself | Code program `sleep_rain_fade` |

## Features most owners never touch

- **Sonos Alarms** — set a 7:00 alarm *on the speaker itself* with a
  playlist and a set volume. Works even if the Mac is asleep, because
  the alarm lives on the Sonos, not the laptop. This is the most
  reliable wake layer.
- **Sleep timer** — native in the Sonos app; the code fade is the
  upgraded version (gradual, not a hard cut).
- **Trueplay / EQ** — 5 minutes in the app tunes it to the room.
  Free sound quality.
- **Spotify/Apple via voice** — once Sonos is linked in the Alexa app,
  "play X on [speaker]" is the fastest interface in the room.
- **Volume limiting** — set a max volume in the app so a mode can
  never accidentally blast at midnight.
- **Line-in / AirPlay (model-dependent)** — if his model has AirPlay,
  the Mac can send *any* audio to it: YouTube, calls' playback, movies.
  Check the model in the Sonos app.

## The rule that keeps it clean
**Sonos = music-quality audio. Echo = voice and information.**
Rain, playlists, movies → Sonos. Alarms you *set by voice*, timers,
questions, announcements → Echo. When both can do a job, route music
to Sonos and talk to Echo.
