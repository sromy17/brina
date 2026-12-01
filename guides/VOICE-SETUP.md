# Voice Setup — House Voice Test + Speaker Gets Ears (guided, short)

Not a numbered session: this sits between Session 3 (announcements,
complete) and Session 4 (the Echo decision, untouched by anything
here). Two independent halves — either can be done first, each takes
minutes, everything is reversible in the apps.

Preconditions:
- At home, at the Mac, project open in Terminal (`.venv` active).
- Sonos app and Alexa app on the phone nearby.
- Nothing here touches the Echo Dot's software. Session 4 rules
  still hold: no updates, no unlock steps, no factory reset.

## Part 1 — Crown the house voice (Samantha ear test)

Why: the announcement script now defaults to Samantha, but she has
never been ear-verified on this Mac. The default system voice on
this machine renders pure silence to file (measured: loudest sample
0); Albert is the proven fallback (loudest sample 17611, heard on
the Sonos in Session 3). This test settles the default in ~1 minute.

1. Generate and measure before playing anything:
   ```
   say -v Samantha --file-format=WAVE --data-format=LEI16@44100 -o /tmp/sam.wav "This is Samantha, testing the house voice."
   python3 -c "import wave,struct; w=wave.open('/tmp/sam.wav'); d=w.readframes(w.getnframes()); s=struct.unpack('<%dh'%(len(d)//2), d); print('loudest sample:', max(abs(x) for x in s))"
   ```
   - Thousands → Samantha renders real audio. Go to step 2.
   - 0 → Samantha is silent on this Mac too. Set the script's voice
     to Albert (`ANNOUNCE_VOICE=Albert`) and stop here — the house
     voice is Albert until a better voice is downloaded in
     macOS Settings > Accessibility > Spoken Content.
2. Hear her on the speaker, through the real script:
   ```
   python scripts/announce.py "This is the house voice, checking in." --sonos --volume 30
   ```
   Success = the sentence is heard in the room and the script ends
   with the restore line, no traceback. Speaker ends stopped/silent.

Done condition: one named voice is ear-verified on the Sonos and is
the script's default. Record which one in SESSION-03-ANNOUNCE.md.

## Part 2 — Speaker Gets Ears (Alexa + Sonos Voice Control on the One)

Why: the Sonos One (Gen 2) has its own microphone and is barely
using it. Per Sonos's own setup documentation, Sonos Voice Control
and Alexa can run on the same speaker at the same time — different
wake words, no fighting. Division of labor stays: "Hey Sonos" =
music only (Classic SVC is processed on the speaker; no audio saved
or sent to the cloud), "Alexa" = timers, questions, routines.

Steps (Sonos app; menu labels may vary slightly by app version):
1. Sonos app → Settings → Services & Voice (under the Bedroom
   system) → Add a Voice Assistant → **Sonos Voice Control** →
   add to the Bedroom speaker.
2. Same screen → Add a Voice Assistant → **Amazon Alexa** → sign in
   and add to the Bedroom speaker. (This puts Alexa *on the One*;
   the Echo Dot keeps its own Alexa — two endpoints, same account.)
3. HARD RULE: if anything offers an upgraded/opt-in Sonos voice
   tier that sends recordings to Sonos's cloud (the new "27voice"
   tier), decline it. Classic on-device SVC only.

Verify, in the room:
- "Hey Sonos, play" / "Hey Sonos, pause" — music obeys.
- "Alexa, set a timer for one minute" — Alexa answers from the One.
- Run one announcement (Part 1, step 2) — code path still works.

Done condition: both wake words work from the speaker itself, and
announcements still land. What it unlocks: Tier 1 #8 on the 50-build
board, and modes can be triggered by voice at the speaker without
the Echo or a skill.
