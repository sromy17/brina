# BRINA — the system's name (chosen by Shravan, Nov 3, 2026)

The home system is called **BRINA** (his name for it — based on
Sabrina; the JARVIS role in this house: ears, voice, brain,
presence, working as one). Her speaking voice is the **Kokoro neural engine** (Voice Engine
build, Nov 3, 2026 — pulled forward from the roadmap because every
macOS `say` voice sounded robotic to him; he heard af_heart and
said "i love it, thats rly good"). Local, free, offline; voice
pack has 54 voices. CROWNED Nov 3, 2026: **bf_isabella**
(British) — his pick from the auditions (af_heart was the
American finalist); she is the code default, and kokoro_gen.py
now speaks en-gb for b* voices. The `say`
path remains as fallback (Albert ear-proven). Speech-text
pronunciations are code, not luck: PRONUNCIATIONS in
app/announce.py maps Shravan -> "Shra Vahn" (two words —
winner of his 7-spelling ear audition Nov 3, 2026; Shruhvahn
rendered shri/shrue-vahn, Shrahvahn stretched to shraaahvahn)
and BRINA -> "Brina" for speech only.
**Tech debt (named, Nov 3):** kokoro-onnx lives in his Homebrew
Python 3.10 because the project venv is Python 3.9 (onnxruntime
dropped 3.9); app/announce.py bridges via scripts/kokoro_gen.py
run under python3.10. Consolidation (rebuild the venv on Python
3.13 — he approved going up-to-date Nov 3) removes the bridge.
The Mac hub is a MacBook Air 15-inch (M3, 16 GB, macOS Sequoia
15.6.1) — comfortably strong enough for the Phase 5 local-brain
ambitions (offline STT, local models).
Remy builds and teaches; Shravan directs and operates. The design
laws from ROOM.md bind BRINA too: professional component names,
per-lamp control, schedules suggest and never force, $0 until the
townhouse, no mains/120V DIY, detection is never identification.

## His chosen builds (25, picked from the 50-board, Nov 3, 2026)
Coded Alarms · Speaker Gets Ears · Rain On Demand · Second Mouth ·
Phone Remote · Modes Go Live · Meeting Warnings · Arrival
Detection · Departure Wind-Down · Movie Mode (Full) · Room Log v1 ·
Dashboard Grid · Voice Cast · Morning Protocol · Live HUD ·
Bridge · Presence Fusion · Gesture Control · Rep Counter · Desk
Presence · Adaptive Suggestions · Focus Guardian · #45 Echo
Unlock (stock root) · #46 Local Voice Satellite · #47 Fully Local
Assistant ("gonna be crazy at 47" — the endgame: BRINA local).

## Build order — dependency-sorted phases

**Phase 1 — Chassis.** Everything later plugs into the running
server, so this comes first:
1. Voice Cast test (Samantha ear-check; Albert is proven fallback)
2. Modes Go Live (server at home, modes execute Sonos steps)
3. Room Log v1 (start the data Adaptive Suggestions will eat)
4. Dashboard Grid (the face of BRINA; grows every phase)
5. Rain On Demand + Coded Alarms (first features on the chassis)
6. Second Mouth (Mac speaks at the desk — trivial once server runs)

**Phase 2 — Voice in, presence begins.**
7. Speaker Gets Ears (Alexa + Hey Sonos on the One; app setup)
8. Phone Remote (Shortcuts -> server; needs Phase 1)
9. Arrival Detection (Wi-Fi join -> welcome sequence)
10. Departure Wind-Down (leaving -> shutdown ritual)
11. Meeting Warnings (his standup times first, calendar later)
12. Movie Mode, Full (needs modes live + log)

**Phase 3 — Awareness.**
13. Morning Protocol (weather + calendar + briefing composition)
14. Presence Fusion (Wi-Fi + Mac activity + time -> room states)
15. Live HUD (Sonos event subscriptions -> real-time dashboard)
16. Focus Guardian (announcement priorities; needs log + fusion)
17. Adaptive Suggestions (needs >= ~2 weeks of Room Log history)

**Phase 4 — The body (one camera stack, three builds).**
18. Gesture Control (hand tracking: pause / volume / skip)
19. Rep Counter (pose counting, ACL-safe movements only)
20. Desk Presence (nobody at desk -> music rests; detection only)

**Phase 5 — Voice bridge and the endgame.**
21. Bridge (Alexa skill + Cloudflare tunnel -> modes by voice)
22. #45 Echo Unlock, stock root (borrowed Intel laptop session)
23. #46 Local Voice Satellite (EchoMuse/EchoLocal; Alexa leaves)
24. #47 Fully Local Assistant (local wake word + offline STT +
    BRINA server as the brain + Sonos as the mouth — no Amazon)

## Working agreement for the phases
Same as Sessions 1–3: one build at a time, explained before it
runs, verified in the room (heard/seen/felt) before it counts as
done. A build is finished when it works with him watching, not
when the code merely runs.

Activation chime SETTLED Nov 3, 2026: "G2 -- Gong Hum Refined"
won a 12-candidate audition (chimes/ folder keeps them all);
baked into app/adapters/sonos.py as a stdlib synth recipe
(brina_activation_v4.wav). Low bell on a hum bed, 1.5s, long
fade, faint glassy sheen.

NORTH STAR (his words, Nov 3, 2026, ~19:04): full voice
control -- "i can come in to the room and just say the thing
i want and it can play." Plus Alexa + Sonos together for
Relax (surround idea). Parked as the direction, not a current
build: the path is Speaker Gets Ears (Phase 2) + the Bridge
(Phase 5). Today's yes/no chips are the placeholder shape of
that conversation.
APP v2 (Nov 3, 2026, his art direction): power-on flow --
Standby screen (one Power button -> G2 chime + greeting via
POST /api/system/activate) then the Control screen (mode
tiles, Now Playing, checklist). Apple Human Interface
language: dark frosted glass, SF type, hairlines, gold
accent. Play on the speaker card is a pure Play again.
Speech volume raised 25 -> 30 (25 was too quiet for the Work
question). Speed: startup warm-up pre-renders all mode lines
and heats the discovery cache; aftermath speaks to the
speaker by direct IP, no discovery wait.

FIX PACK (Nov 3, 2026, evening, his list): (1) mode taps now
return instantly -- all room work runs in a background thread,
stage -> speak -> content, in that order. (2) Workout line is
just "Workout mode engaged."; Sleep line is "Sleep mode
engaged." (3) Sleep is rain for real now: BRINA synthesizes
her own brown-noise rain loop (app/sonos_programs.py
execute_sleep_rain), plays it on repeat, fades 15 -> 4 over
30 min, then pauses; nothing from Spotify can leak into it.
(4) Dashboard gained the Brief panel ("Today" card: weather,
Knicks/Chelsea + big games, calendar when the feed is set,
and a Brief Me button that speaks it) -- GET /api/brief
(5-min cache), POST /api/brief/speak. (5) Calm-voice
auditions pending: scripts/voice_audition.py (bf_alice,
bf_lily, af_nicole, af_sarah at speed 0.94) -- he picks by
number, winner replaces bf_isabella as default.

Power-on greeting SETTLED Nov 3, 2026 (his pick of four):
"All systems online. Welcome home, Shravan. How can I help?"
-- in _speak_live (adapters/sonos.py), pronounced Shra Vahn
by the speech map. Voice: bf_isabella stays (her Relax read
was "so soothing -- thats the one"); calm pacing speed 0.94
is now the Kokoro default.

MUSIC BREAK -- DIAGNOSED Nov 3, 2026 (music_check output +
independent check via Remy's own Spotify connection + web):
ONE root cause for both dead routes -- the Spotify service
inside his Sonos system is in a bad state. Evidence: speaker
refuses service playback with UPnP 804 (= "music service
unavailable / not set up correctly" per Home Assistant's
translation work); Spotify's device list for the account is
EMPTY from both his token and Remy's separate connection
(not even the phone); the phone's Connect picker shows
Bedroom as "Unavailable" (known-but-unusable = stale link).
Community-proven fix for this exact 804: REMOVE Spotify from
Sonos (Account -> Content services -> Spotify -> Remove) and
ADD IT BACK with a fresh sign-in. After that, Remy verifies
from his side (spotify-api devices) -- no terminal runs
needed from Shravan. NOTE: the "beautiful its playing music"
at 18:50 was almost certainly his own tap in the Spotify app,
not BRINA -- route A likely never worked from code.
RESOLVED Nov 3, 2026 (~19:27): he removed + re-added Spotify
in Sonos; Bedroom appeared in his phone's Connect picker and
played; Remy's independent check then showed Bedroom in the
account device list, and Remy started the Relax playlist
("Apt") on Bedroom from his side -- SZA "Good Days" [E]
confirmed PLAYING on the speaker. Route B (Connect) is
healed end-to-end; BRINA's own route B uses the same account
visibility. Root cause entry for the ages: a Sonos music
service can be linked-but-broken (804 + Connect-invisible);
remove + re-add is the cure.

Two ear fixes (Nov 3, 2026, ~19:30): (1) REPEAT leak -- the
sleep-rain loop set the speaker to REPEAT_ALL and never set
it back, so later announcements looped forever (his Work line
on repeat). Announcements now force play_mode NORMAL before
playing, and the rain executor restores NORMAL when it ends
or bails. (2) His name is OUT of the Work line ("sounds hella
unnatural" there): "Work mode engaged. All desk systems at
your disposal. Do you want light music in the background?"
The power-on greeting keeps his name -- that one he chose.

Dashboard v3 + speech humanization (Nov 3, 2026, ~19:45):
- WAKE FIX for the vanishing speaker: his server log showed
  route B "visible: none" at 19:32 while Remy had seen Bedroom
  at 19:28 mid-playback -- Sonos drops out of Spotify's device
  list when idle. spotify_connect now remembers the device id
  (persisted in ~/.brina/spotify.json known_devices; seedable
  via BRINA_SPOTIFY_DEVICE_ID) and plays AT the remembered id
  to wake the speaker, verifying via /me/player. Route A's 804
  persists even after the relink; route B + wake is the way.
- Refresh now ALWAYS lands on Standby (his call): no more
  session restore; Power tap is the only way into Control.
- Your Teams card: live ESPN headlines for Knicks + Chelsea
  (the news?team= endpoint shape; /teams/{id}/news is empty),
  10-min cache, tappable. Now Playing shows artist/album/art.
- Speech humanization (his ear: "3 0 0 pm", weird team names,
  ran through the forecast): the speech layer now rewrites
  clock times to words ("3:00 PM" -> "three in the afternoon",
  "7:30 PM" -> "seven thirty in the evening"), strips accents,
  respells mangled teams (Atletico -> Athletico, Bayern ->
  Byern, Real -> Reyal, Tottenham Hotspur -> Tottnum Hotspur),
  turns % into "percent" and semicolons into full stops (real
  pauses). Weather brief restructured into shorter sentences.
  Sandbox-verified transforms; display text unchanged.

Speed pack + music diagnostic (Nov 3, 2026, ~19:52): his
report -- Work said "music on at 10" but the room heard
nothing, while Remy's cloud read showed the RELAX playlist
PLAYING on Bedroom (SZA, 0:30 in) at speaker volume 15. Cloud
truth vs speaker truth disagree; new scripts/diag_music.py
prints both (SoCo state/uri/volume + Spotify devices/player),
fires route B at the work playlist, re-reads both, and prints
a verdict (zombie Connect session vs call-not-landing vs
volume/source). Speed work: Sonos discovery cache 120s ->
1800s + discover(timeout=3) (a cold discovery inside a tap
was the big variable lag); announcements no longer fetch the
speaker queue when nothing is playing; the speech file
server is now one persistent quiet threading server instead
of spin-up/shutdown per line; the tapped mode tile lights
instantly and the heavy re-render trails 4s behind the tap
instead of blocking it.

Resume fix + conversational brief (Nov 3, 2026, ~20:10):
- ROOT CAUSE of "music on but nothing playing": announcements
  restore by replaying the interrupted track URI directly --
  for Spotify Connect sessions that URI is the dead 804 route,
  so every announcement that interrupted Spotify left the
  speaker STOPPED on the speech file and orphaned the cloud
  session (diag BEFORE state proved it). restore_with_resume
  now detects Spotify snapshots and resumes via Connect
  (spotify_connect.resume: transfer+play, fallback to the
  track). Also: diag showed his TOKEN's device list empty and
  the wake path unseeded outside the server shell -- the seed
  env var must ride along on diag runs too. Manual unwedge for
  a wedged session: unplug speaker 10s -> play to Bedroom from
  the phone Spotify app once -> BRINA.
- Conversational brief v1 (his direction: reporter-style,
  wonders, talk WITH him): transitions ("Let's start with
  your teams"), spotlight big game + rotating wonder line,
  rotating tails/sign-offs, tech headlines (HN, whole-word
  keyword filter -- 'ai' inside 'jailbreaking' taught us),
  and a QQQM/VXUS money line from Nasdaq's public API
  (information only). ESPN standings routes probed = dead
  (404/empty) -- NO standings claims until a source exists;
  form/streak mining ("coming off a win over...") and the
  podcast-transcript style study are the parked v2 of this.

Route verdict + favorites probe + daily word (Nov 3, 2026,
~20:25): the seeded diag STILL failed -- Spotify rejected the
play-by-remembered-id (falls through to can't-see), and his
dev token's /me/player is entirely empty while other clients
see a session. Route B is therefore NOT a reliable primary in
this house: only official-app-initiated sessions make Bedroom
API-visible, and announcements kill those. New direction:
Sonos-NATIVE playback -- scripts/diag_favorites.py probes
(1) queue URIs tagged with the Spotify account serial from
MusicService (the suspected missing sn= behind the 804s) and
(2) Sonos Favorites created in the Sonos app (BRINA Relax /
BRINA Workout / BRINA Work), which carry Sonos's own service
binding. Whichever path shows PLAYING gets wired into modes.
Brief: daily tech term added (26-term bank, plain definition
+ usable sentence; fun fact on weekends) -- he wants to build
his own clear speech, not just hear hers.

RESEARCH VERDICT + music rebuild (Nov 3, 2026, ~20:35;
report: research_notes/sonos-spotify-soco-playback-20261104-0049):
Spotify's Web API cannot start playback on Sonos AT ALL --
Sonos is a restricted Connect device (HA Spotify docs and
Spotify staff say so outright). That retires route B as a
primary AND the wake-by-id theory (cached ids are 'not
guaranteed' and restricted devices refuse commands). Hand-
built x-sonos-spotify URIs were also malformed: sid in a URI
is 9 or 12 on S2 (231 was neither; 2311/3079 are DIDL service
types), and the account serial is not discoverable on S2.
The working routes are Sonos-native, now in app/sonos_music.py
as a speaker-VERIFIED chain: (1) Sonos Favorite reference,
(2) ShareLinkPlugin (the HA Sonos recipe: x-rincon-cpcontainer
+ SA_RINCON DIDL, no sid/sn), (3) Connect as legacy last
resort. main._play_music rewired to the chain; modes pass
their BRINA <Mode> favorite names. scripts/diag_all.py runs
every path against the Relax playlist and prints a PASS/FAIL
table judged only by the speaker's own state. If ShareLink
also 804s, research says it's the household Sonos<->Spotify
link itself, not the URI. Favorites caveat: re-create after
any re-link (stale binding) -- his are to be created fresh.
Brief v2: team FORM lines are live (ESPN schedule endpoints;
e.g. 'coming off a 2-0 win over Manchester United'), and the
daily word now alternates a tech bank with a Fidelity/ICE
bank (pre-trade compliance, fiduciary, benchmark, expense
ratio, settlement, KYC/AML, audit trail, AUM...) -- his call
to build knowledge for the tech world AND Fidelity.

SHARELINK VERIFIED IN-ROOM (Nov 3, 2026, ~20:08): diag_all
results -- Favorite FAIL (no BRINA favorites exist; not
needed), ShareLink PASS + ShareLink-URL PASS (speaker itself
reported playing 'But Me' from the Relax playlist), Connect
FAIL (as research predicted -- irrelevant now). BRINA's modes
ride ShareLink from here; favorites are an optional faster
first hop he can skip. Bonus structural win: ShareLink music
lives in the speaker's QUEUE, so announcement snapshot/restore
works natively on it (the orphaned-session bug class dies).
restore_with_resume now short-circuits when the plain restore
already has real content playing. Remaining proof: a full
dashboard mode tap on the restarted server.

Three fixes (Nov 3, 2026, ~20:12, from his server log):
(1) NameError killed every mode's music thread -- my rewire
used `name` where the endpoint's variable is `mode_name`;
fixed. (2) The Work-answer race: tapping Yes while her spoken
question was still restoring let the restore stomp the new
playlist and the fallback replayed her line ('she just says
her line again'). Speech and music now share one ROOM_LOCK --
they can never interleave. The answer path also logs its chain
verdict now. (3) Power-on volume: chime + greeting played at
whatever volume the speaker sat at (10 = whisper); activation
now sets 30 first.

Log hygiene + rain guard (Nov 3, 2026, ~20:17): the tracebacks
he pasted are BrokenPipe noise from the rain/tone file servers
(speaker closes a probe connection) -- both servers are quiet
now. Sleep's fade executor gained a generation guard: any
non-Sleep mode cancels it and a newer Sleep supersedes it, so
executors can never fight over the room. Open question back to
him: whether the rain he heard started AT his Sleep tap (by
design) or mid-music (a bug) -- his 'she got to stream them'
suggests the modes streamed, which would make this the first
full in-server ShareLink success.

SESSION PAUSED (Nov 3, 2026, 23:12 -- pick up tomorrow):
State of play: ShareLink streams in the modes per his report
("she got to stream them"); 2052 drop (NameError fix, room
lock, greeting volume 30) installed with receipts 1/2
confirmed. The 2018 drop (quiet rain/tone servers + rain
generation guard) was SENT but its install is UNCONFIRMED.
Open questions for tomorrow: (1) did the rain he heard start
at his Sleep tap (by design) or mid-music (bug -- needs the
[brina] lines)? (2) greeting volume at 30 re-test. (3) 2018
install + receipts (2, 2). Everything else on the board --
arrival-music arrival half, match alerts' first real firing,
calendar ICS hookup, launchd always-on, Phase 2 -- waits
behind those.

Power-on acknowledgment (Nov 4, 2026): powering on while his
own music was playing did NOTHING visible -- activate_system
skipped the ritual when PLAYING ("don't hijack"). Right
instinct for the music, wrong feedback for the human: Power
now always acknowledges -- if music is playing, the greeting
runs through the announcement pipeline (music ducks ~4s,
resumes after); if idle, chime + greeting as before.

CUT-OFF ROOT CAUSE + FIX (Nov 4, 2026): every spoken line was
truncated to its first syllable ("All sy--", "sle--") and the
old music then resumed. The announce wait treated ANY
non-PLAYING state as 'line finished' -- but a Sonos buffering
an HTTP file flickers PLAYING -> TRANSITIONING -> PLAYING
mid-line, so the snapshot restore fired ~1s in and stomped
the line. Completion is now duration-anchored: STOPPED must
read twice in a row, or the WAV's own duration (+3s cap) must
elapse; TRANSITIONING is explicitly a flicker, not the end.
Proof: tests/test_announce_timing.py drives the real
speak_on_sonos against a fake speaker with the exact flicker
script -- line held 2.20s of 2.0s (plus clean + never-starts
cases), and tests/test_sonos_music.py covers the chain. All
green Nov 4. scripts/live_room_test.py replays the whole
sequence against the real speaker with a timestamped state
timeline for in-room verification.

Repeats bug (Nov 4, 2026): lines looped ("relax mode relax
mode...") and music flashed 0.5s -- the running server was
still the pre-fix build (30s PLAYING-wait) AND the speaker
carried a leftover REPEAT_ALL from Sleep's rain: under repeat,
a one-file line never ends, so the old wait burned its full
30s while the line looped. Defenses now layered: the duration
cap (1140) makes looping impossible in the announce path;
_speak_live forces NORMAL before the greeting; the live test
clears repeat at start and restores NORMAL at the end. Server
restarts are load-bearing -- new code only counts once the
process is relaunched.

LIVE TEST ALL PASS IN-ROOM (Nov 4, 2026, 11:34): relax music,
line held 5.4s over music with no cut-off and no volume blast,
music resumed, workout switch with a real audible title
('One Step Closer'), rain. His ears agreed with the table this
time. Clarified for him: the live test is a diagnostic that
isolates pieces (music-only switch, line-over-music) -- the
SHOW is the dashboard, where every mode speaks its line FIRST
and then starts its content. Remaining for Phase 1 closure:
the full dashboard show on the restarted server.

CONNECT RESTORE FIX + FULL E2E (Nov 4, 2026): built
tests/test_server_e2e.py -- the REAL server booted against a
fake Sonos scripted as his room (Connect session, empty
queue), driven through the actual HTTP endpoints. It
reproduced his Power bug exactly (restore -> play_uri ->
UPnP 804 -> speaker dark). Fix in restore_with_resume: a
Connect snapshot (was_playing, empty queue, Spotify URI) is
now restored by re-queueing the track via ShareLink --
native and verified; the song restarts from the top (the
honest price; the alternative was silence). All suites green
Nov 4: e2e 5/5 (power hands music back, relax, work+yes,
sleep rain, off), announce timing 3/3, music chain, server
entry. He asked to see verification HERE before downloading
anything else -- zip ships only on his go.

Work playlist swap (Nov 4, 2026): BRINA_WORK_PLAYLIST is now
his deep-coding playlist 0ojIpfTvW8xp27gd8oiqVp (replaces
37hmJYv6wFFQOkIT2krb6k). E2E re-run with the swap + a Workout
step added: 6/6 PASS (power, relax, workout, work+yes, sleep,
off).
Parked idea (his, Nov 4, 2026): a fitness coach on Workout
mode -- voice-led coaching once the voice work (Phase 2)
lands. Not built; noted so it is not lost.

Text Room (Nov 4, 2026): scripts/text_room_test.py -- the e2e
harness productized for him: boots the real server against
the simulated speaker (Connect session start, flicker, 804)
and narrates the whole show as text (BRINA SAYS / MUSIC
PLAYING / volumes / PASS-FAIL). Silent, touches no Sonos --
safe to run during meetings; he pastes the transcript back
for troubleshooting. His note stands that the 1220 in-room
run 'still has issues' -- specifics pending from him; the
sim's starting state can be re-scripted to match whatever
he reports.

Shuffle (Nov 4, 2026, his ask): playlists no longer start at
track 1 every time -- ShareLink/Favorite starts now set
SHUFFLE_NOREPEAT, and snapshots capture + restore play_mode
so an announcement interrupting the music hands shuffle back
instead of stranding it on NORMAL. Verified: e2e gained a
'playlists start shuffled' assert; all suites green.

Choreography (Nov 4, 2026, his ask): a tap changed the screen
instantly while the sound took ~3s -- it read as broken. The
mode thread now narrates its stage to /api/room-modes/status
(speaking -> music/rain -> ready) and the dashboard polls it
every 350ms: the tile pulses gold, her line appears as a
subtitle while she says it, then 'Starting the music...', and
Now Playing re-renders the moment the room reports ready --
the wait is designed instead of silent. Verified in e2e
(new 'status endpoint narrates the room' assert; 8/8).
His end-state vision (same message): the daily brief adapts
to the time of day with live scores/stuff woven in -- that is
the Phase 3 direction; brief v2 + match alerts are its seed.
Alexa plan drafting delegated in parallel (Session 4 decision
doc + cohesive Echo+Sonos concepts) -> ALEXA-PLAN.md.

Feit bulbs GO (Nov 4, 2026, his call): the townhouse-deferral
gets a deliberate exception -- Walmart pickup planned ~Nov 5
with the meal-prep run. Prep done ahead of the hardware:
app/adapters/tuya.py (TinyTuya, LOCAL control; config at
~/.brina/tuya_devices.json; registered in build_adapters only
when that file exists), tinytuya added to requirements-real,
mapping tests green (tests/test_tuya_adapter.py). Weekend
session shape: pair bulbs (Feit/Smart Life app) -> free Tuya
IoT project -> tinytuya wizard extracts id/ip/local_key ->
config file -> per-lamp role assignment in the room (bedside
warm/dim, tall bright/daylight) -> Text Room + in-room verify.
Mode-stage light wiring lands in that session, once which
bulb sits in which lamp is a room fact, not a guess.

Ambient Console v1 (Nov 4, 2026) -- his six design answers,
locked: (1) work-hours console DENSE but macOS-clean (widget
cards, translucent, brand palette); (2) game time = score is
the hero, details still visible underneath; (3) display-only
EXCEPT clickable article links; lives in its own fullscreen
Space so his Mac stays one swipe away; (4) wallpapers =
landscapes with MOTION (his forest aerial + the wave-lines
image he sent -- motion and modernity are the point; the
console's own background is a slow BRINA-palette flow field
in that image's spirit); (5) soundscapes = fireplace +
crickets for night; (6) Fitness Coach counts OUT LOUD, timers
for sets (ab work etc.), end-of-session summary mandatory;
movements fine-tuned later. Built: /console page + /api/scores
(ESPN with scores/status) + /api/markets (structured ETF
quotes) + /api/tech (HN headlines with links). The software
arc order stands: Console -> Wallpaper sync -> Soundscapes
-> Fitness Coach. His monitor arrives ~Nov 5; the Mac becomes
the side display (brain + face), work laptop on the monitor.

Phase 1 VERIFIED IN-ROOM (Nov 4, 2026, ~15:54): he ran the
show -- "its all working rn... i love it actually." Two
taste calls landed the same minute: (1) Work music 10 -> 15;
(2) WAKE MUSIC: after the morning Power greeting or the
spoken brief, if it is 05:00-10:30 local and the speaker is
idle, BRINA starts the Relax playlist at 15 (shuffled) --
_wake_music_if_morning in main.py; a PLAYING speaker is
never hijacked. He missed the /console page entirely (the
dashboard looked unchanged) -- a gold "Open the Ambient
Console" link now sits on the standby screen itself.

Console v2 (Nov 4, 2026): v1's flow-line background got his
verdict -- "basic, kinda kiddy." His bar, verbatim in spirit:
Apple-grade motion or a landscape with a little movement;
Material Design discipline; "breathtaking, Tony Stark in
this era." v2 = a living landscape: four SVG pine ridgelines
(generated tree-toothed silhouettes) drifting on 80-150s
eased loops, two mist bands, a breathing gold glow, and
phase lighting (dawn/day/dusk/night re-light sky + ridges;
stars fade in at night). Cards went Material: tonal
translucent surfaces, 24-28px radii, layered shadows,
emphasized easing, staggered rise-in, tabular numerals.
The stroke-field idea is retired unless it can be done at
true Apple fidelity -- v2 does not attempt it.

Console v3 (Nov 4, 2026) -- the deep rebuild. His screenshot
verdict on v2: composed like a template, empty boxes with
equal weight, no identity, "doesnt look like tech bro made
this." Research applied: (1) Apple StandBy/HIG -- one
focused idea per zone, hero type huge, density matched to
glance distance, night = monochrome tint; (2) JARVIS --
elements stay small/peripheral until the moment promotes
them: the STAGE rearranges by priority (live game > his
game today > music as poster > the day); (3) Material 3 --
tonal ladder from the single forest seed, type as roles,
DISPLAY TYPE IS REGULAR/LIGHT WEIGHT (heavy bold reads
"app"; light-and-huge reads "designed"). The wordmark
decision: BRINA appears ONCE -- letterspaced (0.46em)
light capitals over a hairline gold rule + "HOME CONTROL -
BEDROOM" micro-caps -- premium-audio restraint, no pills.
Full-viewport poster grid (identity band / time|stage|rail
/ ruled strip), 100dvh, no void. COLLAPSE LAW: a zone with
no data disappears (games strip, teams, ETFs) -- an empty
box is a bug, not a state. Bug found from his screenshot:
team headlines were empty because news items carry
"headline", v2's JS read "title"; fixed, headlines now
clickable via their ESPN links, module hides if truly empty.

Console scene v3.1 (Nov 4, 2026): layout LOVED, landscape
background rejected -- "feels like Roku... homey... this is
the high tech home system we made, it needs to look that
way." Landscape scene RETIRED. New scene = the instrument:
aurora color-field mesh (visionOS-style, blurred, 95-140s
drifts), an etched dot matrix fading radially (instrument
panel), concentric sonar rings etched behind the stage
(dashed rings rotating on 260s/420s loops -- the Sonos
motif), one gold hairline at the strip boundary. All at
whisper opacity: tech reads through precision, not
brightness. Phases re-light the aurora (dawn gold, dusk
ember/indigo, night deep blue + dot field brightens like
instrument lights). Layout/wordmark/stage law unchanged.

Ollama brain layer (Nov 17, 2026, his call from the Sure
setup): the llama3.1:8b he is installing for Sure's AI chat
also powers BRINA -- same Mac, http://127.0.0.1:11434, $0,
local-only. DESIGN LAW: the LLM interprets, BRINA's existing
code executes; hard-coded commands stay instant, the model
is the fallback behind a validation gate (closed JSON intent
vocabulary, allowlisted actions, enum-checked params);
questions are answered ONLY from a context pack built by
existing data functions (brief_data, scores, news, quotes,
device state) -- the model phrases, the data decides.
Full spec: OLLAMA-PLAN.md (build order 0-4, test-gated;
v1 = free-form modes, natural music asks, spoken Q&A).

Morning Mode build (Dec 1, 2026, his direction from main
chat): away-shift layered builds like the game chat, BRINA
live before Sabrina arrives Wed Dec 2 ~4pm. His vision:
a detailed morning display on the Roku screen; morning
assembly = wake path (Roku auto-on workaround ladder or an
Apple-grade phone UI as the trigger); Morning Mode shows
the morning workout list, weather, meetings (Google Calendar
via the brief feed, hard-coded fallback = approved bridge),
watchlist, sports, tech; camera rep counting is the LAST
layer. Layer 1a SHIPPED Dec 1 (code-checked, in-room verify
pending): app/morning.py + GET /api/morning + /morning page
(instrument design) + morning_config.json (workouts +
meetings_fallback, editable, no restart). Meetings payload
always names its source (calendar/fallback/none) -- fallback
never poses as live. Workout list seeded with his PT staples
as a DRAFT for him to correct. Next layers: 1b Roku morning
scene in the channel, 2 wake ladder (smart-plug schedule /
CEC / phone trigger; his Ultra ignores ECP power -- known),
3 phone UI polish, 4 camera counting (MediaPipe, spec first).

Wake path deep dive (Dec 1, 2026, sourced; full shortlist in
chat): PRIMARY = BRINA scheduler + ECP wake. Key finding:
his 4670RW is NOT on Roku's auto-power-savings model list
(4800/4802/4850 only) -- the player is designed to stay on;
what blanks is the screensaver + the monitor's no-signal
sleep. PowerOn was the wrong key all along (a TV-control
command); Roku's own guidance says a remote KEY PRESS wakes
the player and the picture returns, and ECP keypress/launch
are exactly that, acting on the player. The sideloaded
channel's launch id is "dev". Monitor half is physics: it
must sleep from NO SIGNAL (not be switched off), sit on the
Roku input (or auto-scan on), Deep Sleep off -- then the
returning HDMI signal wakes it in ~10-15s. FALLBACK =
smart-plug hard cycle (Kasa -- BRINA already speaks it) +
BRINA polls ECP and launches Morning Mode; needs the
monitor's auto-power-on-AC setting, costs ~$12, ~1 min boot
tax. Sonos native alarms = music-only backup layer, not a
trigger (BRINA's scheduler conducts; the Sonos can't fire
the screen). Alexa routine = voice garnish for the Echo
session, not a wake mechanism on a player+monitor (lane's
live search failed in the dive -- lowest confidence, flagged
to him). CEC/1-touch play = input-switching for TVs; desk
monitors rarely implement it; enable harmlessly, count on
nothing. WIRED: app/roku.py launch() + scripts/
morning_wake.py (gate + assembly: Home -> launch dev ->
greeting -> spoken brief; wake block in morning_config.json,
enabled=false until his in-room ECP test passes).

Layer 1b (Dec 1, 2026): the Roku channel gains a MORNING
face (face 3; UP/DOWN now cycles 4 faces). New MorningTask
polls /api/morning every ~30s; the scene renders greeting +
day/weather line, TODAY (meetings, with the source labeled
on screen), MORNING WORKOUT, WATCHLIST + SPORTS, and a TECH
strip. Auto-promote law: the first morning payload of a
channel launch promotes HOME -> MORNING once; a face he
picked himself is never overridden. Channel build 0009,
packaged as brina-screen-20261201-1230.zip with the server
URL baked in and the placeholder verified absent (the
v2.0.2 lesson). BrightScript is code-checked only (XML
parses, sub/function blocks balance) -- sideload + his eyes
are the real test, per law.

Layers 3+4 (Dec 1, 2026, his push: Sabrina should SEE the
morning routine work, workouts uploaded + tracked):
- app/assembly.py: the assembly sequence, ONE implementation
  for the scheduled watcher AND the new POST /api/morning/
  start (the phone button). scripts/morning_wake.py delegates.
- GET/POST /api/morning/wake: phone-readable/writable wake
  schedule (writes morning_config.json).
- Layer 3 PHONE UI at /phone (static/phone.html): Apple-grade
  surface -- Morning Assembly hero button, scheduled-wake
  toggle, room modes, music transport + volume, workout card,
  Roku wake/launch/face controls.
- Layer 4 TRACKING: app/workout.py + workout_log.json --
  completions from taps, camera sets, or the phone all land
  in one per-day log. /api/morning reports workout_progress
  and marks done exercises (checkmark rides the detail text,
  so the Roku Morning face shows it with NO channel update).
  Endpoints: /api/workout/complete, /camera, /today,
  /summary (summary SPEAKS on Sonos -- his mandatory
  end-of-session summary law).
- CAMERA page at /workout: MediaPipe Pose in-browser, joint-
  angle rep counting (static/rep_counter.js, node-tested:
  geometry + hysteresis + jitter), counts OUT LOUD via the
  phone, 30s rest timer between sets, sets auto-log.
  Camera-countable: push-ups / squats / crunches by name;
  floor PT work gets a big TAP button instead. Pose model
  loads from the jsDelivr CDN (needs internet on the phone).
  All suites green + live HTTP smoke of the full loop
  (complete -> morning progress -> checkmark line) Dec 1.
  Code-checked; in-room verify is his, per law.

Ollama brain layer Steps 1-3 (Dec 1, 2026): app/llm.py +
app/intents.py + POST /api/ask, Ask boxes on dashboard and
/phone. Design law holds: fast-path phrasebook first (model
never consulted), llama3.1:8b only as fallback behind the
validation gate (closed vocabulary, enums, volume clamp),
questions grounded in a context pack from existing data
functions. Layer is env-gated (BRINA_LLM=on) and purely
additive -- brain off = BRINA exactly as before, questions
get an honest offline clarify. Awaiting his Step 0 (Ollama
check on the Mac) + BRINA_LLM=on at launch + in-room verify.

## Dec 1, 2026 (evening) -- modern look, automation first, GitHub

- **Design: green + gold RETIRED** (his call -- "old royal").
  All surfaces now run the modern graphite system: near-black
  neutrals, white type, ONE signal-blue accent (#4F8CFF),
  glass panels. The Roku channel already lived there.
- **Automation over tapping** (his call): the morning now
  runs itself. The Roku Morning face's first poll of the day
  (src=roku) fires the spoken assembly once -- he just wakes
  up, presses Home on the Roku remote, opens BRINA, and his
  day starts. The /workout page auto-starts his next
  unfinished exercise. The phone page is demoted to a backup
  remote; nothing in the morning needs it.
- **Always-on:** launchd agents (scripts/install_launchd.sh)
  run the server (caffeinate-wrapped, so the Mac stays
  awake) and the morning watcher at login, self-restarting.
- **GitHub is the delivery pipeline** (sromy17/brina):
  commits land under Shravan's name only; his Mac updates
  with git pull. Zips are retired.
