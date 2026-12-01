# BRINA x Ollama -- Integration Spec
### Drafted Nov 17, 2026, ahead of the session. Status: READY TO BUILD.

## The idea in one line
One local model (llama3.1:8b via Ollama, on the same Mac BRINA
already runs on) becomes BRINA's *understanding* layer. BRINA's
existing code stays her *hands*. The model never touches a
device: it returns one small JSON intent from a closed
vocabulary, and the tested code that already runs the room
executes it.

## Design law (agreed with Shravan, Nov 17, 2026)
- Hard-coded commands stay instant and deterministic. The LLM
  is the FALLBACK for everything the phrasebook doesn't cover,
  never the front door.
- Local-only, $0. Ollama serves http://127.0.0.1:11434; BRINA
  runs on the same Mac, so she calls it directly -- no Docker
  bridging, nothing leaves the machine.
- Honest 8B expectations: an 8B model is good at picking from
  a small menu and phrasing short grounded answers. It is not
  a researcher. This design never asks it to be one.

## Where it plugs in (real code, today's tree)
- NEW app/llm.py -- thin Ollama client.
  healthy(): GET /api/tags, 1.5s timeout, result cached 30s.
  chat(messages, max_tokens): POST /api/chat, stream off.
  Config from env: BRINA_OLLAMA_URL (default
  http://127.0.0.1:11434), BRINA_OLLAMA_MODEL (default
  llama3.1:8b), master switch BRINA_LLM=on. Switch off or
  Ollama down = module inert, BRINA untouched.
- NEW app/intents.py -- the router, three stages:
  1. FAST PATH (0 ms): normalized keyword/phrase match
     against the phrasebook (relax, work mode, brief, off,
     play my workout playlist...). A hit executes immediately;
     the model is never consulted. Mode taps keep today's feel.
  2. LLM FALLBACK: system prompt = the action menu below +
     live room state (current mode, what's playing, time of
     day). Temperature 0.1, num_predict <= 60. The model must
     answer with ONE JSON object from the contract, nothing else.
  3. VALIDATION GATE: JSON parse -> action in allowlist ->
     params in enums (mode in work/relax/workout/sleep/off;
     playlist in relax/work/workout; volume clamped 0-50).
     Fail any check -> clarify, never a guessed action.
     Malformed JSON -> the canned miss line. There is NO path
     from model output to a device except through this gate.
- NEW POST /api/ask in app/main.py -- body {"text": "..."}.
  Runs the router in a background thread (the mode-tap
  pattern: respond instantly, the room reacts async) and
  returns {heard, action, reply}. Execution reuses the exact
  functions the dashboard already calls: activate_room_mode(),
  _play_music(), speak_on_sonos() (Kokoro bf_isabella, vol 30),
  the work-answer flow. Zero new device code.
- Dashboard: one text input on the Control view -- "Ask
  BRINA" -- her reply renders as a line beneath it. The
  Console stays display-only (standing law); the Roku Screen
  can show the last exchange in a later pass.

## The intent contract (complete v1 vocabulary)
  {"action": "activate_mode", "mode": "relax"}
  {"action": "play_music", "which": "workout"}
  {"action": "stop"}
  {"action": "set_volume", "level": 20}
  {"action": "brief"}
  {"action": "answer", "text": "..."}
  {"action": "clarify", "text": "..."}
answer = a question, phrased from the context pack, spoken
(<= ~45 words; the full text also lands in the dashboard).
clarify = she didn't understand, or it maps to nothing real.

## Grounding (answers without invention)
Questions get a CONTEXT PACK assembled from functions that
already exist and are already trusted: brief_data() (weather,
calendar), todays_scores(), get_news(), etf_quotes(), live
device state (mode, now playing, volume). System-prompt rule:
answer ONLY from the pack; if it isn't there, say so. The
model phrases -- the data decides. (Same law the spoken brief
already lives by: facts come from code, words can be hers.)

## Latency budget (ceilings; measured live in the session)
- Fast path: instant, unchanged.
- Intent call: hard timeout 8s, expected 1-3s on the M3.
  A timeout plays the canned miss -- never unexplained dead air.
- Q&A: num_predict <= 120 (~2 spoken sentences max).
- The phrasebook NEVER waits on the model.

## First wave (what v1 understands beyond the phrasebook)
1. Free-form mode language: "make it cozy in here" -> relax;
   "I need to lock in" -> work; "wind down" -> sleep;
   "kill everything" -> off.
2. Natural music asks: "something chill" -> relax playlist;
   "gym music" -> workout; "focus beats" -> work playlist.
3. Room/day questions, answered out loud from the pack:
   "is it gonna rain today?" / "what's on my calendar?" /
   "how did the Knicks do?" / "what's playing right now?"

## Build order (every step test-gated -- standing law)
0. Verify Ollama (2 min, his terminal):
   curl http://127.0.0.1:11434/api/tags  -> llama3.1:8b listed.
   (He is installing it for Sure regardless.)
1. app/llm.py + tests/test_llm.py -- a stub Ollama HTTP
   server (the fake-speaker pattern): healthy / down /
   timeout / bad-JSON all covered before real wiring.
2. app/intents.py + tests/test_intents.py -- stubbed model
   replies: valid intent executes the right stub action;
   unknown action -> clarify; malformed JSON -> miss; fast
   path provably never calls the model.
3. POST /api/ask + dashboard Ask box; the Text Room sim
   gains an ask pass (cozy -> relax, rain question -> answer,
   nonsense -> clarify).
4. Ship (unique zip, grep receipts, full restart commands)
   + in-room verify with his ears. His verdict = done.
5. LATER, not v1: brief summarization (model re-words
   brief_data; the template brief stays as fallback), Screen
   showing the last exchange, voice input when the Echo
   bridge lands (Phase 2) -- the typed ask is its rehearsal.

## Failure honesty
- Ollama app closed or model missing -> health check fails,
  the Ask box hides itself, and every other part of BRINA is
  exactly as it was. The LLM is an add-on, never a dependency.
- Model stalls or rambles mid-conversation -> timeout/miss,
  no action taken. In a bedroom, silence beats a wrong action.

## Open questions for Shravan (decide at session start)
1. Answers spoken out loud by default (JARVIS-style), or
   text-first with a "say it" tap? Rec: speak the short ones.
2. Ask box on the dashboard Control view only for v1 --
   console stays display-only. OK?
3. Same llama3.1:8b as Sure (one download, two systems)?
   Assumed yes; flag only if Sure lands on a different model.

STATUS (Dec 1, 2026): Steps 1-3 BUILT + shipped (zip 1430).
app/llm.py (env-gated client, health cache), app/intents.py
(fast-path phrasebook -> LLM fallback -> validation gate ->
grounded context pack), POST /api/ask + GET /api/ask/status,
Ask boxes on the dashboard (#ask-slot) and the /phone page.
Tests: test_llm.py (stub Ollama server; the env gate makes
ZERO http calls when off), test_intents.py (fast path never
consults the model; off-spec model output -> clarify; volume
clamped; offline question -> honest clarify). Live smoke:
cozy -> relax mode via fast path; rain question with the
brain off -> offline clarify; volume 20 executed.
REMAINING: Step 0 (his Mac: curl 127.0.0.1:11434/api/tags)
and Step 4 (launch the server with BRINA_LLM=on added to the
env line, in-room verify). One deviation from spec, deliberate:
the Ask box does not hide when the brain is offline -- it
labels itself and direct commands keep working through it.
