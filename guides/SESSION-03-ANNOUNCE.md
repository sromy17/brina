# Session 3 — Announcements (COMPLETE — Nov 3, 2026)

**Root cause, proven by measurement:** on his Mac, `say` with the
**default voice** writes well-formed files of *pure silence*
(44.1 kHz WAV, loudest sample **0** via afplay + a Python sample
check). Naming a built-in voice fixed generation instantly —
**Albert rendered loudest sample 17611** and was HEARD on the
Sonos at 14:27 ("i heard albert bro"). The speaker, network, and
control code were innocent the whole time.
Fix baked into `generate_tts_macos`: always generate with a named
voice ($ANNOUNCE_VOICE or "Samantha") in WAV/LEI16@44100, and
`assert_not_silent` measures every generated file before it is
served — silence now raises an error instead of playing.
(Samantha as default is not yet ear-verified on his Mac; Albert
is the proven fallback. First script run next session verifies.)
Albert's voice sounds like a whispery robot because he IS one of
the original novelty Mac voices — that is the bit, not a bug.

## What happened live (Nov 3, 2026)
Attempt 1 (original script): speaker fetched announce.aiff twice
(HTTP 200), but nothing was heard; restore then crashed on an
invalid pause (UPnP 701, already-STOPPED speaker). Two code bugs
found and fixed the same day:
- restore_speaker: pausing a STOPPED speaker is an invalid
  transition — now state-checked; restoring a stopped speaker only
  resets volume (no track reload, no queue stomp).
- announce wait: fixed ~0.45s/word sleep replaced with transport-
  state polling (wait for PLAYING, then for not-PLAYING).

Attempt 2 (fixed script): clean run, "Announced on Bedroom and
restored", one GET 200 — **still nothing heard in the room.**

Attempt 3 (manual, no script): `say` -> AIFF -> afconvert to WAV
(LEI16), served by `python -m http.server` from /tmp, play_uri at
volume 60. Speaker fetched loud.wav twice (200). **Still silent.**
Volume restored to 25 and the server killed afterwards — the room
was left meeting-safe.

## What the evidence proves / rules out
- Network, discovery, control, HTTP serving, speaker fetch: PROVEN.
- Speaker transport enters and leaves PLAYING around the files.
- Common denominator of every silent attempt: the audio content
  came from macOS `say`. The WAV attempt kept `say`'s sample rate
  (afconvert changed the encoding, not the rate).
- UNKNOWN: whether the generated files contain audible speech at
  all on the Mac itself — the afplay check was offered but its
  result was never reported.

## Next diagnostic (one command, splits the problem in two)
    afplay /tmp/loud.wav
- Mac plays the voice -> the file is good; the speaker is
  rejecting/resampling `say`'s output format/rate. Next step:
  regenerate at 44.1 kHz end-to-end (afconvert -d LEI16@44100)
  and/or test a known-good system sound
  (/System/Library/Sounds/Glass.aiff) through the same pipeline.
- Mac plays silence -> `say` is generating empty audio on this
  machine (voice not downloaded / generation fault); fix
  generation first (voice/rate flags), speaker is innocent.
Do NOT declare announcements working until sound is heard in the
room — server logs are delivery receipts, not proof of audio.
