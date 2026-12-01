# Session 5 — Roku Adapter (Nov 5, 2026)

## Why
The ASUS monitor kept squatting on the Roku's fish screensaver:
the Roku (HDMI 2) broadcasts 24/7, so the monitor's auto input
detection never had a reason to fall back to the laptop (HDMI 1)
when the laptop woke. His 4670RW has NO Settings -> System ->
Power menu (that's Roku TVs / newer players), so the
"auto power savings" fix does not exist on this model. BRINA
sending PowerOff itself is the fix — instant, not 20 minutes.

## What shipped
- `app/roku.py` — ECP client (stdlib only). POST /keypress/<Key>,
  GET /query/device-info. Address from the ROKU_IP env var at
  launch; never in code.
- Roku prereq: Settings -> System -> Advanced system settings
  -> Control by mobile apps -> Network access = **Enabled**
  (Limited blocks keypresses incl. power). 1-touch play OFF
  (CEC grab) — done Nov 5.
- Mode hooks (`app/room_modes.py`): Work -> roku "off",
  Relax -> "on", Off -> "off". Sleep/Workout untouched.
  `roku.apply()` never raises: a dead Roku skips its step and
  the mode still lands (one-dead-brand rule).
- Routes: GET /api/roku/status, POST /api/roku/power {state},
  POST /api/roku/keypress {key}. Health reports roku_configured.
- Dashboard: a "Screen" card (hidden unless ROKU_IP is set)
  with Roku on / Roku off / Home / Play-Pause + a state line.
- Tests: tests/test_roku.py — stub HTTP server proves the wire
  format, the device-info parse, and apply()'s no-raise rule.
  7 passed before shipping.

## Launch line (server tab — ALL vars, every time)
ROKU_IP=<roku address> ADAPTER_MODE=real plus the three
BRINA_*_PLAYLIST vars, then uvicorn as usual. Missing ROKU_IP
= no Screen card and mode Roku steps skip with a log line.

## In-room finding (Nov 5, supersedes the power plan above)
Dashboard Home keypress WORKS through the new routes; Play on
the Home screen launches the highlighted tile (ECP Play = "play
what's selected" there; it is only a real pause mid-playback).
POWER DOES NOT: curl keypress/PowerOff gets an LED ack flash on
the Roku, but /query/device-info still reads power-mode
PowerOn moments later. The 4670RW receives ECP power commands
and does not sleep on them. (Same reason his remote's power
button never worked: that button is a TV power button — players
have no true off, only sleep, and this one won't sleep on
command.) Still to test: whether Control other devices ->
System standby gates it. Fallbacks if not: monitor joystick
input shortcut (2-sec manual reclaim), or a Kasa smart plug on
the Roku's power brick (BRINA already has a Kasa adapter;
signal truly dies -> monitor falls back instantly).

## In-room verification (the only proof that counts)
1. Screen card -> Roku off: Roku sleeps, monitor falls back
   to the laptop input on its own.
2. Roku on: Roku wakes (the monitor does NOT steal back —
   1-touch play is off on purpose).
3. Work mode tap: Roku dies as part of the mode.
4. Relax tap: Roku wakes; leave it idle -> fish.

## Track B — BRINA Screen channel (built Nov 5, install pending)
He passed on the smart plug ("na we not buying that") and
asked about jailbreaking the Roku: none exists on OS 15.2.
The sanctioned door is Developer Mode -> one sideloaded
channel of our own. His design call: "modern professional
tech coder look" (defaults shipped: charcoal #101216 + BRINA
gold #B99256 + cream type; photos in the idle rotation were
asked about, unanswered).
- Server: GET /api/screen (app/screen_data.py) — brief data +
  room-mode state as one JSON; sections degrade independently.
- Channel: roku-channel/ in this repo (manifest, main.brs,
  BRINAScreen scene: native clock + weather/calendar/fixtures/
  status from /api/screen every 60s, DataTask poller, channel
  icons + splash generated in brand colors).
- source/config.brs carries a BRINA_SERVER_NOT_SET placeholder:
  the Mac's LAN address is baked in at package time, never
  committed. Install = his dev-mode enable (remote sequence,
  his own dev password, never in chat) + upload the zip at the
  Roku dev portal (user rokudev).
- BRINA launches it later via ECP /launch/dev once installed.

## Queued behind this (his picks, Nov 5)
- #7 Big-Screen Morning Brief (Mac plugged in -> brief
  fullscreen on the ASUS).
- #8 Voice Remote (keypress vocabulary already in roku.KEYS;
  needs a voice path decision).
- #3 Meeting Mode (suggest 10 min before calendar meetings?
  his design law: suggest, never force — unconfirmed).
- Parked: Fish Mode ("cool idea"), Game Day launch (he does
  not use ESPN — ask what he watches Knicks/Chelsea on first).

## Screen 2.0 spec (his design brief, Nov 5, 2026)
He pasted an Apple-design-team brief: tvOS/StandBy-grade
ambient face. ADOPTED as the BRINA Screen design language:
aerial-style motion wallpaper, glass (vibrancy) bento cards,
hero clock top-left, status pill top-right with breathing
emerald dot, complications = Up Next / Weather / Teams /
Now Playing, SF-style typography, 48px+ insets, zero clutter.
Roku translations (honest limits): no live backdrop blur on
Roku -> glass = crafted translucent panels with rim light
over the moving wallpaper; no SF Pro -> bundle Inter (Light/
Regular/Medium); wallpaper = procedural 12s seamless loop
(emerald/gold refractions, generated in-house, served from
static/screen/wallpaper.mp4, 235KB). Web console gets the
literal spec (real backdrop-filter) in the redesign chunk.
Data layer upgraded same day: /api/screen v2 carries the
5-day forecast (verified live), live scores (todays_scores),
and Sonos now_playing with art (route gathers it). Fixtures
engine FIXED: ESPN's Knicks abbreviation is "NY" (Warriors
"GS"), code searched "NYK"/"GSW" -- Knicks were invisible
daily; Nov 4 Bulls game missed. Fixed + regression-tested
against the real ESPN payload; Nov 5 verified a true
no-games day (no Knicks/Chelsea anywhere on ESPN).

## Aerial picks (Nov 5, 2026 — from the gallery page)
His 16, gallery numbering: 1 Greenland day, 2 China,
3 Greenland night, 6/7/9/12 China (9 = b2-1, the Great Wall
mist champion), 20 Hong Kong night, 22 Dubai night,
25 NYC night, 35/37 LA day, 38 Dubai day, 48/55 SF day,
51 NYC day. Saved as aerial-NN-place.mov in static/screen;
the /api/screen feed lists them as the rotation (server
support added same day). Downloads run on his Mac straight
from Apple's phobos CDN (~6Mbps files, ~2GB total).

## Queue add (Nov 5, evening): Roku audio through the Echo, no phone relay
Tonight's workaround WORKS but is "lowk a process" (his
words): Roku app private listening -> iPhone -> Bluetooth ->
Echo Dot. Verdict: too many steps for daily use. The real
task: when the Roku plays, its sound comes out of the Echo
automatically, zero phone involvement.
Known physics: the 4670 cannot pair audio-out to the Echo
directly; the Dot has no aux-in; the Sonos One has no inputs
at all. Candidate routes for the research spike:
(a) HDMI audio extractor on the Roku's HDMI + a Bluetooth
transmitter paired to the Echo (small hardware spend, needs
his approval under the money law);
(b) the unlocked Echo (Track C) as a network audio sink +
a sender grabbing the Roku stream;
(c) nothing in the Roku app is automatable (closed app).
Permanent-tier fix remains a soundbar in the townhouse era.

## Session close (Nov 5, ~9:34 PM) — where things stand
- v1's stuck clock/CONNECTING root cause PROVEN by the Roku
  debug console itself: "func_name_resolver failed resolving
  'brinaserver'" in DataTask — the Task-thread namespace law.
- Screen 2.0 built (Inter fonts bundled, glass PNG panels,
  aerial Video rotation, 4 cards, status pill, remote keys:
  faces/OK-refresh/Play->Sonos relay via POST
  /api/screen/remote). Server feed v2 live in repo (forecast,
  scores, now_playing, wallpapers list). Packages:
  home-control-starter-screen2-20261105-2150.zip (server),
  brina-screen-channel-v2.0.1-20261105.zip (channel).
- v2.0 compile error #1: unterminated JSON string in relay()
  (lines 195-197) — fixed in v2.0.1 with chr(34) construction.
- v2.0.1 install: ERROR AGAIN, details NOT captured — he
  closed for the night before pasting the console output.
  TOMORROW'S FIRST STEP: nc 10.5.1.236 8085, reinstall,
  paste the new compile lines. Do not guess-fix blind.
- Roku->Echo audio: phone-relay works (private listening ->
  BT) but "lowk a process"; queued as its own spike (see
  earlier entry). Sonos One CANNOT take TV audio (no inputs).
- His closing ask: think about designs + ways to maximize
  the setup. Brief delivered in main chat Nov 5 night
  (screensaver entry point, mode-aware faces, ECP auto-
  launch, crossfade polish, 4K Mac pull, live-game hero).

## Session 6 — Screen 2.0 install, root cause found (Nov 6, 2026)
Reinstall of v2.0.1 with the debug console listening (nc -> 8085)
captured it: 3 syntax errors (&h02) at BRINAScreen.brs 196-198 —
the onKeyEvent face-switch block. Cause: **`step` is a reserved
word in BrightScript** (For...Step); using it as a variable name
is a syntax error, and all 3 lines using it errored. Thursday's
"unterminated JSON string in relay()" diagnosis was WRONG (the
relay string was a red herring; v2.0's 195-197 errors were the
same step lines, one line earlier before the chr(34) line was
added). Packaged file verified byte-identical to repo source, so
this was a code bug, not a packaging bug. Fix: renamed `step` ->
`faceStep` (only occurrence in the channel; grep-verified no
other reserved-word identifiers). Shipped as
brina-screen-channel-v2.0.2-20261106.zip, receipt-checked inside
the zip (lines 196-198 = faceStep, zero "step =" left).
Install result: pending his reinstall with console listening.
STILL OPEN: aerial download count (want 10) + whether the
screen2 server zip is installed/restarted with the full env
line — both asked Nov 6, not yet answered.
- v2.0.2 COMPILED + LAUNCHED Nov 6 (photo proof: hero clock,
  dateline, pill, 4 cards, hint line all render) — but no data
  and wallpaper stuck at 0%. Cause #2 (packaging, agent's miss):
  v2.0.2 shipped the literal "BRINA_SERVER_URL" placeholder;
  Thursday's zips had it replaced with http://10.5.1.251:8000 at
  package time, the v2.0.2 build skipped that step. PACKAGING
  LAW from here on: every channel zip gets (1) token replaced in
  BRINAScreen.brs + DataTask.brs, (2) in-zip grep receipt for the
  real address + zero tokens before it ships.
- v2.0.3 built Nov 6 with Mac IP reconfirmed (10.5.1.251,
  unchanged) and receipt-verified. His curl to localhost:8000/
  api/screen printed NOTHING = server not running on the Mac.
  Restart with the full env line + retest ordered before the
  v2.0.3 install, so the face lights up on first launch. If the
  retest 404s, his Mac copy predates screen2 -> install
  home-control-starter-screen2-20261105-2150.zip first.
- v2.0.3 RESULT (Nov 6, ~1:25 PM): FACE IS LIVE with real data
  (photo-verified): weather 65 + forecast, Teams line, Up Next,
  Now Playing reading the Sonos live (track + volume), pill,
  clock. REMAINING BUGS: (1) remote keys do nothing — focus:
  the Video node steals focus when it starts and keys die with
  it; (2) no background video even though his Mac HAS all 10
  aerials (ls-verified) and the feed serves all 10 URLs +
  wallpaper.mp4 returns 200. Server/network/codec unknown —
  instrumented instead of guessed.
- v2.1 shipped Nov 6: focus re-asserted in playWallpaper +
  every onData cycle; print() on every keypress, every
  playWallpaper URL, every video state + error code/msg;
  bounded error handling (all-fail -> hold gradient, retry on
  next 60s data cycle instead of hot-looping); forecast strip
  now highs-only at 13px (was clipping: "SUN 64/..."). The
  small clock at the pill's right edge in photos is Roku OS's
  own overlay, NOT in the channel (verified: no such node in
  the XML) — not removable from the channel, ignore it.
- Aerials on his Mac: 01 greenland, 02 china, 03 greenland,
  06 china, 09 china, 20 hong-kong, 35/37 los-angeles,
  51 new-york-city, 55 san-francisco — all present Nov 6.
- ROOT CAUSE OF THE FREEZE — CAUGHT LIVE (Nov 6, 13:43): the
  debug console broke into the BrightScript debugger on a
  runtime error in onClock, BRINAScreen.brs line 57:
  `bar.height = h` with bar = Invalid. Cause: init built EQ bar
  node ids with StrI(i), and **StrI pads positive integers with
  a leading space** (" 1"), so findNode("eq 1") found nothing
  and m.eq filled with invalids. Whenever music was playing,
  the per-second EQ animation crashed onClock; with the
  debugger attached (nc 8085) each crash SUSPENDED ALL THREADS
  — retro-explains v2.0.3's "dead remote + stuck video + frozen
  UI" and v2.1's 10-second-late pause. The video was collateral:
  its last state before the freeze was "buffering", fetch
  pattern in the server log (200 + 206 on aerial-01, H.264
  1080p per mdls) was healthy. LESSON: any id/name built with
  StrI needs .trim(); per-second callbacks get invalid guards.
- v2.2 shipped Nov 6: findNode uses StrI(i).trim(), init only
  pushes valid nodes, EQ block guards bar <> invalid. Receipts
  verified in-zip. Awaiting his install + instrumented run:
  expect video state buffering -> playing, EQ bars dancing,
  no debugger breaks.
- v2.2 RESULT (Nov 6, 13:49, photo): AERIAL PLAYING FULL-SCREEN
  (Greenland), all cards live, EQ bars dancing. Crash fix
  confirmed as THE blocker. His notes: album art blank; text
  washes out on bright scenes (wants legibility that adapts to
  the scene); volume display lags (60s poll); pill too big --
  kill "BRINA - STANDBY", wants a tiny corner chip "BRINA" +
  green dot only; layout/content vision: 4 bottom cards are
  not sacred -- Teams deserves prominence, wants news + a
  daily rotating item (tip / stretch / fun fact) and faces he
  can flip through in the morning (v2.4 "faces" expansion);
  wallpaper cuts feel random/abrupt -> wants dwell + smooth
  transitions. SCRAP LIST: aerial-01-greenland (day/ice, the
  first that played) scrapped Nov 6 by moving it to
  static/screen/scrapped/ (feed rescans live, no restart).
  More scraps expected as he watches them.
- v2.3 shipped Nov 6: dip-to-black fade on scene changes
  (Timer-driven veil) + 90s minimum dwell (short scenes loop);
  mini corner pill ("BRINA" only, dot keeps breathing); deeper
  card glass (alpha 148->192) + bottom gradient band + brighter
  secondary text; DataTask poll 60s->15s; relay pokes an
  immediate refresh (volume display lag mostly poll lag, not
  hardware). Album art + calendar still open (see below).
- CALENDAR: scripts/morning_brief.py reads $BRINA_CALENDAR_ICS
  (comma-separated secret iCal URLs). Never in chat/code --
  he pastes it into the server launch line in his terminal.
  Connects Up Next + dashboard + spoken brief at once.
- ALBUM ART: main.py _now_playing absolutizes Sonos art via
  get_album_art_full_uri; both test tracks showed the blank
  placeholder, so check pending: feed's actual art_uri value
  (empty vs a speaker URL the Roku can't load).
- v2.3 was BUILT but never shipped standalone (folded into
  v2.4 below). SCRAP (his command, given Nov 6): move
  aerial-01-greenland.mov to static/screen/scrapped/ —
  feed rescans live. Install status of the scrap: unconfirmed.
- AUTONOMOUS TEST SESSION (Nov 6, ~13:52-14:20, during his
  scrum — his ask: work/test on the agent machine, no UI):
  (1) Full .brs audit: reserved words CLEAN; StrI sweep found
  a REAL latent bug — ClockTask built minutes with untrimmed
  StrI, so at :05-:09 the clock would render "1:0 5 PM".
  All StrI( now .trim() (channel-wide, incl. dateline).
  Block-balance smoke: all files balanced.
  (2) Album art: new server-side PROXY — GET /api/screen/art
  fetches the current track's art from the speaker and
  re-serves it (60s cache); /api/screen rewrites art_uri to
  the proxy with a per-track key. Channel: loads art only on
  URI change, retries a failed Poster load twice with a
  cache-buster, clears stale art when playback stops.
  (3) Scene-adaptive legibility v1: feed carries
  wallpaper_themes (01/02/06/09/35/37/51/55 bright; 03, 20
  + fallback dark); channel relaxes tint/band over dark
  scenes, full strength over bright ones.
  (4) Feed now also carries headlines (Knicks/Chelsea via
  news.py) + daily word/fact (brief_extras banks) — data
  prep for the v2.5 faces build.
  (5) TESTS, all on the agent box: FastAPI integration test
  with a stub art server — feed rewrite, proxy bytes +
  content-type, cache path, no-art 404: ALL PASS. Repo
  suite: 24 passed (one pre-existing stale test fixed —
  test_room_modes_listed still expected the Nov 3 four-mode
  set; Workout made it five).
  Shipped: brina-screen-channel-v2.4-20261106.zip (includes
  ALL of v2.3: fade+dwell, mini pill, deeper glass, 15s poll,
  relay poke) + home-control-starter-screen24-20261106.zip
  (server). In-zip receipts verified for both.
  NEEDS HIS EYES (2 min): install server zip + restart with
  the full env line (+ BRINA_CALENDAR_ICS when he pastes it),
  install channel, confirm: art renders, pill is tiny, scene
  changes dip smoothly, volume readout feels live.
- CALENDAR STEP (his, terminal only): add
  BRINA_CALENDAR_ICS=<secret iCal URL> to the launch line.
  Get it: Google Calendar > Settings > (calendar) > Integrate
  calendar > "Secret address in iCal format". Never in chat.
- CALENDAR BUG FOUND + FIXED (Nov 6, 14:02): his screenshot
  proved the ICS link IS configured (feed returned the
  "clear today" line, which only prints when feeds exist)
  but his Mon-Fri "Shravan Work" block didn't match. Cause:
  morning_brief matched `start.date() == today` on DTSTART
  only — the documented v1 limit — so every recurring event
  was invisible after its first occurrence. Fix: RRULE
  expansion (occurrence_on) in scripts/morning_brief.py:
  DAILY/WEEKLY/MONTHLY/YEARLY, INTERVAL, COUNT, UNTIL, BYDAY
  (incl. 1FR/-1FR), BYMONTHDAY, EXDATE. Unit-tested with a
  synthetic ICS (work block created Oct 5 shows Fri Nov 6
  8:00 AM; EXDATE/COUNT/UNTIL/all-day/UTC cases pass) +
  repo suite still 24/24. Shipped as
  home-control-starter-screen241-20261106.zip (cumulative:
  includes the 2.4 art proxy + themes). His steps: unzip
  over, restart with the SAME launch line (ICS var in it),
  re-run the calendar curl. If still clear after this, the
  pasted link is for a different calendar than the one
  holding the work blocks — grab that calendar's secret
  link the same way (multiple links = comma-separated).
- Also visible in his 14:02 screenshot: rotation healthy
  end-to-end (aerial-02 finished -> wallpaper 1 aerial-03
  buffering -> playing), scrap of 01 confirmed in the feed.
- CALENDAR FIX VERIFIED IN-ROOM (Nov 6, 14:17): his curl
  returned ['You have 1 thing on the calendar today.',
  'At 8:00 AM: Shravan Work.'] — the recurring Mon-Fri
  block now expands correctly against his REAL feed.
  Calendar connection = DONE (ICS var lives in his launch
  line; restart via up-arrow recall preserves it).
  Shravan: "for now lets do this i like it more" — current
  face direction approved. Remaining v2.4 in-room checks:
  album art render, volume readout liveliness, mini pill,
  dip transitions (channel zip install status unconfirmed).
- V2.4 VERIFIED IN-ROOM (Nov 6, 14:28 photo): tiny corner
  pill (BRINA + green dot) live; Up Next shows the calendar
  ("At 8:00 AM: Shravan Work"); weather 62 overcast +
  forecast; Teams correctly says no games today; Now
  Playing live ("under the mat" — sombr, VOL 31, EQ bars).
  OPEN WATCH ITEM: the album-art box looked empty/dark in
  the photo — could be async load timing or a dark cover;
  if the next track is blank too, debug the art proxy.
- WORKFLOW DECISION (Nov 6): Shravan takes UI/UX ideation
  to Gemini for inspiration; Remy stays the builder — he
  brings concepts back and they get implemented in the real
  channel with the real constraints. A self-contained
  Gemini prompt (vision, why, current state, constraints,
  end goal: mode-aware faces + screensaver) was written
  for him Nov 6. Faces expansion (v2.5) waits on his
  inspiration pass; feed data (headlines, daily item) is
  already flowing from server 2.4.
- FOUR GEMINI STYLES received (Nov 6, 14:35). All four
  reintroduce a "BRINA - STANDBY" pill he killed at 13:49
  and three drop gold for Apple system colors (his screen
  law Nov 5: charcoal + gold, no blue). Flagged to him with
  a recommendation (tiny chip stays; gold thread stays,
  green/red ONLY as market up/down semantics). Also: the
  styles assume PORTFOLIO data (they say VOO/QQQ — he holds
  QQQM/VXUS) and tech news. Server groundwork BUILT same
  day: app/markets.py (Yahoo chart API; Stooq returned
  empty from the sandbox so Yahoo is primary; QQQM/VXUS/SPY
  with price, day change %, 20-pt spark) wired into
  screen_data as "markets"; unit-tested (stub) + LIVE-
  verified from the agent box (real quotes returned).
  Tech headlines already flow via brief_extras. Faces
  build (4 styles as Up/Down-switchable views) is the next
  chunk, pending his accent call.
- ACCENT SYSTEM DECIDED (Nov 6, 14:48): ADAPTIVE — gold
  thread on warm scenes, Apple palette on cool scenes.
  STANDBY pill confirmed dead. Warm thread micro-choice
  (Apple systemOrange #FF9F0A vs his muted gold #B99256)
  put to him as a one-tap; his stated goal: "all looks
  together" favors systemOrange. Screen design law UPDATE:
  the Nov 5 charcoal+gold LOCK is superseded for the
  Screen — Apple palette is the base system now.
- ASSET RESEARCH DONE (Nov 6, subagent, sourced):
  (1) Modern sylvan aerial catalog = 114 scenes (feeds:
  sylvan.apple.com/Aerials/2x/entries.json) vs our classic
  53 — biggest next grab; aerial-tizen catalog is a MIT
  model for organizing categories. (2) Custom fonts ARE
  supported in sideloaded channels (pkg:/fonts + Font node;
  static TTF, mind the ~4MB package cap). SF Pro + SF
  Symbols are OUTSIDE Apple's license on Roku (embedding
  prohibited) — his informed call only; clean path = Inter
  full weights / Manrope (OFL). (3) Icons: Lucide (ISC) /
  Phosphor (MIT) replace SF Symbols; Weather Icons TTF
  (OFL) loads as a Font node and maps 1:1 to Open-Meteo
  codes the server already uses. (4) Textures: procedural
  wins — Mac generates grain/glass PNGs (stdlib PNG or
  Pillow), skip packs. (5) HARD LESSONS: Roku Video node
  cannot gapless-loop HTTP streams (seek-before-EOF);
  dev mode holds ONE sideloaded package — the future
  screensaver MUST ship inside the channel package.
  (6) 4670 = HDR10 only, NO Dolby Vision — Apple HDR
  aerials are DV-based; stick to 1080p SDR encodes.
- SCREEN 2.5 SHIPPED (Nov 6, ~15:00): five faces cycled by
  UP/DOWN — 0 HOME (v2.4 layout), 1 DOCK (Style 1: portfolio
  / tech / today+weather / media+sports), 2 HERO (Style 2:
  big art + QQQM spark-bar chart + right stack), 3 TICKER
  (Style 3: XL clock, floating lines, scrolling bottom
  ticker, clip-group + 50ms timer), 4 HUD (Style 4: market
  watch + tech feed left, weather/calendar/now-playing
  right, center open). Adaptive accent LIVE in code:
  feed wallpaper_moods (family warm/cool + dark) drives
  header/EQ colors — warm = systemOrange FF9F0A, cool =
  systemBlue 0A84FF; market green/red are semantic only.
  ALL text recolored cream->Apple white scale. New crafted
  panels generated (stdlib PNG): 528x140, 560x452, 408x216/
  140/128/148, 1232x54 ticker, radial glow. Tiny chip on
  every face; STANDBY never returns. Static checks green:
  XML well-formed (ampersands escaped), anchored blocks
  28/28, if 67/67, for 27/27, zero reserved ids, zero
  untrimmed StrI, every BRS id present in XML. Server 2.5
  cumulative (markets + moods + tech). NOT in v2.5: fixture
  countdown timers (needs epoch in feed), daily word/fact
  in the ticker (shape risk), screensaver entry (must ship
  inside this same package when built). Awaiting in-room
  photo per face.
- AERIALS 114: catalog pulled from the aerial-tizen MIT
  mirror (sylvan blocked from the agent box). Gallery page
  at ~/workspace/brina-aerials-114/index.html — all 115
  entries grouped, Remy's 15 nature-first picks badged
  (Iceland waterfalls + midnight sun, Patagonia glaciers
  + Torres del Paine, Yosemite mist + golden El Cap,
  Grand Canyon morning mist, Liwa amber dunes, Scotland
  moody Highlands, Hawaii Na Pali, Tahiti Waves, Palau
  golden jellies, Humpback Whale, North America Aurora,
  Antarctica). Downloads happen from HIS Mac against the
  real entries.json when he confirms picks.
- SPOTLIGHT ALERT idea (Nov 6, 15:01, his screenshot of an
  Apple Sports-style alert): he wants THAT format on BRINA
  — bold headline, linked-blue title line, 2-3 line summary,
  and a PHOTO — "when I log onto the thing, top right corner
  or in one of the modes with news." Queued as the v2.6
  headline feature AFTER 2.5 verifies in-room: a Spotlight
  card for the top team story (rotating with tech news) on
  the news-bearing faces (Dock / Hero stack / HUD). Data
  path is ready: ESPN news API (app/news.py) already returns
  headline + description + link per article; add the
  article image URL server-side and serve it through an
  art-proxy twin so the Poster loads reliably. Sequencing
  law: do not stack 2.6 on unverified 2.5.
- Also noted: Chelsea at Sunderland, Sun Nov 8, 9 AM ET —
  the alert's fixture; first Teams content the new faces
  will carry this weekend.
- V2.5 VERIFIED IN-ROOM (Nov 6, 15:32): faces cycle on
  Down, he likes them; TICKER is his favorite face; FF
  scene-skip praised ("great touch"). His v2.6 list:
  (1) ticker scroll SLOWER; (2) ticker needs stocks +
  weather IN it (richer segments); (3) IMAGES for tech
  news — the article's main picture; (4) Chelsea/Knicks
  content in the ticker face; (5) "weather things still
  aren't there" on the faces he flipped through (Ticker
  has no weather block — gap identified); (6) COHESION:
  "missing that million dollar feel" — pill reads spaced
  weird at top (measured: pill is 156 wide, text ends ~87px
  before the pill's right edge, and its right margin is
  38px vs the 64px left grid). v2.6 = polish build:
  pill rebuilt to fit content on the 64px grid, Dock cards
  aligned to Home's y, ticker enriched + slowed + weather
  block, tech images via og:image + proxy, team Spotlight
  (photo + headline) top-right of the Ticker face.
- THREE MODES DECISION + V2.6 SHIPPED (Nov 6, 15:33): he
  collapsed the five faces to three — HOME (background,
  time, weather; super basic), DENSE (sports, stocks, LOT
  of tech news, calendar, weather, important alerts —
  "make it nice"), MUSIC (big album art, screen dims,
  small clock in the corner). "i feel like we can rly do
  it with those 3." The ticker bar he loved survives as
  the bottom strip of DENSE (slowed to 2px/60ms, segments
  now carry prices + full weather + team headlines).
  Server 2.6 (built before the pivot, still exactly what
  Dense needs): news.py captures article images; tech
  stories resolve og:image server-side; /api/screen/proxy
  serves story photos by key; img_stamps are crc32 mod
  100000 — a raw crc32 overflows BrightScript int32 and
  StrI() would have crashed fillDense (caught pre-ship).
  Channel 2.6: pill rebuilt (pill2.png 92x36 shown, right
  margin now matches the 64px grid, no empty tail); Home
  = clock + weather trio only; Dense = 380/380/360 column
  grid on a 16px rhythm (SPORTS / PORTFOLIO+spark / TECH
  tall panel with photo / WEATHER / CALENDAR / TOP ALERT
  with photo) + ticker; Music = dimveil 0.5 + 360px art +
  glow + EQ + mini clock. Checks: blocks 24/24, if 57/57,
  for 18/18, ids cross-checked both ways, suite 24/24.
  Channel zip 215,846 bytes. Awaiting in-room photos
  (Dense is the money shot; Music with a song playing).
- V2.6 VERIFIED IN-ROOM (Nov 6, 15:46, three photos):
  Dense WORKS — tech og:image photo (Cybertruck), TOP
  ALERT with the Chelsea photo (his screenshot format,
  live), ticker loaded, chip fixed, weather/calendar/
  portfolio/spark all live. He loves Home. Photo defects:
  (1) TOP ALERT headline's 3rd line printed ON TOP of the
  description (alHead h=84 vs alDesc y=128); (2) SPORTS
  panel hollow on no-game days (2 lines in 256px);
  (3) tech panel dead space at the bottom; (4) spark bars
  floated high in their panel; (5) MUSIC album art STILL
  blank (raw speaker art URL — the v2.4 watch item, never
  actually worked); (6) he questioned the orange.
- V2.7 SHIPPED same hour answering all of it: a GEOMETRY
  LINT (~/geolint pattern, /tmp/geolint.py) now runs
  pre-ship — it flags the exact alert overlap on the v2.6
  file (204x22px) plus a deTemp/deWea box touch; v2.7 is
  CLEAN (72 boxes). Alert rebuilt (headline capped at 2
  lines, desc full-width below), Sports fills with team
  headlines on no-game days, tech photo taller + 6 stories
  server-side, spark lowered to a 52px baseline, Music art
  goes through the /api/screen/art proxy keyed per track,
  dim deepened to 0.6. NEW KEYS: Left/Right = prev/next
  track (server _sonos_skip on /api/screen/remote).
- COLOR LAW FLIPPED (Nov 6, his "does the orange look
  weird"): the orange IS Apple's dark-mode systemOrange
  #FF9F0A (light mode #FF9500) — the clash was orange text
  on an orange canyon. Accent now goes COMPLEMENTARY:
  warm scene -> systemBlue #0A84FF, cool scene ->
  systemOrange #FF9F0A. Reversible in one line if he
  hates it.
- REMOTE 1/2 BUTTONS answered honestly: Roku's personal
  shortcut buttons only LAUNCH channels (he can set one to
  open BRINA); they cannot send commands to the server and
  no channel can intercept them. Inside the channel every
  key is ours. Meeting-mode trigger belongs on the
  dashboard/phone (when he works, the Roku is not the
  active input); the 4670 ignores ECP power, so the
  HDMI-flip dream runs through ASUS auto-detect/CEC, not
  Roku power — CEC experiment queued.
- ROADMAP given to him: screensaver entry (BRINA as the
  Roku screensaver), 114-aerial picks download, mode-aware
  faces (morning Dense / live-game Sports hero / late-night
  dim Home), dashboard Meeting one-tap wired to sleep the
  Screen, then Feit/Tuya + Echo tracks.
- V2.7 VERIFIED IN-ROOM (Nov 6, 16:01, Dense photo): TOP
  ALERT fixed (no overlap), SPORTS fills with headlines,
  blue accent live (his verdict: "cool but idk" — headers
  go white + accent tick in the redesign). ALBUM ART
  STILL BLANK on Music. Code autopsy: feed passes
  now_playing through; the route rewrites art_uri to the
  server proxy with a per-track md5 key; the proxy fetched
  whatever the speaker answered and trusted its
  content-type — Sonos getaa can answer 200 with an XML
  error page, which the Roku Poster silently rejects.
- V2.8 SHIPPED (art-focused): proxy now validates MAGIC
  BYTES (JPEG/PNG/GIF/WebP) before serving, derives the
  content-type from the bytes, and falls back to a second
  source (the adapter's _art_uri straight from the
  speaker). Channel loads the feed's art_uri verbatim
  (the ?t= reinvention removed). Diagnostic if still
  blank: curl the /api/screen/art endpoint while playing
  — 200 + tens of KB = proxy healthy (channel branch);
  404 = no art in _now_playing; 502 = speaker fetch dead.
- MARKETS REDESIGN BRIEF (Nov 6, his words): Dense becomes
  a FINANCIAL dashboard — "more graphs, more tech bro
  finance." Per-holding charts incl. candlesticks (NOTE:
  TradingView widgets are web embeds, Roku cannot run
  them; server-rendered candle PNGs from Yahoo OHLC are
  the route), a rotating hero chart across ALL holdings
  (taxable QQQM/VXUS/ARTY + ROTH — tickers ASKED, not on
  file), tech/AI news as ONE main story that shuffles
  (each story its own card, talking-points filter: new
  models, Jensen/Nvidia, OpenAI/Anthropic moves — job
  posts like the UpCodes one are the anti-example),
  calendar as a real day timeline with durations on the
  right, sports demoted to the ticker only, weather a
  compact strip (its own home is the Home mode),
  background dimmed on this mode too, cohesive single
  grid. Awaiting his go + Roth tickers to build v3.
