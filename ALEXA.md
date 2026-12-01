# Maximising Alexa — the Echo is the room's voice front-end

The Echo's job is NOT playing music (that's Sonos). Its job is being
the **zero-effort interface** to everything else: you talk, routines
fire, the room changes. All of this is free, in the Alexa app, no code
required to start. The code version (a Smart Home Skill) comes later
and plugs into the same modes — see the bottom.

## Set this up once (10 minutes, in the Alexa app)
1. Link **Sonos** in the Alexa app (Settings → Music, and set the Echo's
   default speaker / speaker group to the Sonos) — now every music
   command lands on the good speaker automatically.
2. Name things clearly: the Sonos = "Sonos", this room = "Bedroom"
   (or "Shravan's Room"). Routines get much easier with clean names.
3. Set a **max routine volume** for nighttime announcements so a
   12am routine never shouts.

## Routines to build — one per Room Mode
In the Alexa app: More → Routines → + . Pattern for most of them:
**When:** Voice → your phrase. **Actions:** in the order listed.
"Alexa will say" lines are the Echo confirming + reading your one
manual step out loud — that's how a non-smart lamp joins a voice scene.

### "Alexa, start my day"  (or trigger: your 7:00 alarm dismissed)
Actions: Weather → Calendar (today) → Play morning playlist on Sonos
→ Say: "Workout time. Tall lamp if you want it bright."
*You get a briefing + music + the one lamp decision, hands-free
while getting ready.*

### "Alexa, I'm working"
Actions: Play focus playlist on Sonos, volume ~4 (Alexa scale) →
Notifications off / Do Not Disturb on this Echo →
Say: "Desk lamp on if it's still dark. Blinds when the sun's up."

### "Alexa, video call"
Actions: Pause Sonos → Say: "Tall lamp on. Everything else off."
*(30 seconds before a Zoom, said from your chair.)*

### "Alexa, evening mode"
Actions: Play chill playlist on Sonos →
Say: "Calm lamp and desk glow on. Tall lamp off."
*(This is the 7-8pm mode, by voice from the couch/kitchen.)*

### "Alexa, movie time"
Actions: Sonos volume up → Say: "Desk glow on, tall lamp off."

### "Alexa, good night"
Actions: Play rain sounds **on Sonos** → Set a sleep timer /
volume fade if offered → Enable Do Not Disturb → Set tomorrow's
7:00 alarm (confirm) → Say: "All lamps off. Rain's on with a fade."
*One phrase ends the day: audio handled by routine, lamps are your
one walk around the room, alarm is set for tomorrow.*

### "Alexa, change of plans"  (the flexibility valve)
Actions: Disable/snooze tonight's scheduled routines where offered →
Say: "Got it — no more suggestions tonight. Manual only."
*Weekends and weird days get this phrase. The system backs off
instead of nagging — by design (see ROOM.md, flexibility law).*

## Everyday maximisers (no setup, just use them)
- **Timers everywhere:** workout intervals, shower, laundry, cooking —
  "set a 12 minute timer" beats a phone you have to touch.
- **Announcements:** from the Alexa app on your phone, announce to the
  room ("dinner's ready") — also how a future version of our app can
  speak through the Echo.
- **Reminders by voice in the moment:** "Remind me at 5 to hit the
  gym" — captured when you think of it, hands-free.
- **Lists:** a running "room list" / shopping list by voice, checked
  on the phone at the store.
- **Drop In / calling:** quick intercom to the room from the phone app.
- **Bluetooth speaker fallback:** the Echo can pair to the Mac as a
  plain Bluetooth speaker — handy second audio path (Sonos is better;
  this is the spare).
- **Questions at speed:** conversions, weather at RTP, commute, sports
  scores — voice is faster than unlocking a phone mid-shower/mid-cook.

## Later, with code (when we want the next level)
An **Alexa Smart Home Skill** (AWS Lambda, free tier) lets Alexa call
*our* FastAPI modes directly: "movie mode" would run the real mode —
Sonos steps executed by our server, manual checklist pushed to his
phone — instead of a parallel routine. Build the routines first
(they define the behaviour), then replace their middles with the
skill one mode at a time. Don't expose the home server directly to
the internet for this; the skill / a proper tunnel is the safe path,
and the starter app has no auth yet by design.
