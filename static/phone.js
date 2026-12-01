/* BRINA phone control -- thin client over the existing API. */
const $ = (id) => document.getElementById(id);

async function jget(path) { const r = await fetch(path); if (!r.ok) throw new Error(path); return r.json(); }
async function jpost(path, body) {
  const r = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) });
  if (!r.ok) throw new Error(path);
  return r.json();
}

function tickClock() {
  $("p-clock").textContent = new Date().toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" }).replace(/\s?[AP]M/i, "");
}
tickClock(); setInterval(tickClock, 1000);

/* --- Morning assembly + scheduled wake --- */
let wakeCfg = {};
async function loadWake() {
  try {
    wakeCfg = await jget("/api/morning/wake");
    const days = (wakeCfg.days || []).join(" ");
    $("wake-detail").textContent = wakeCfg.enabled
      ? `${days} · ${wakeCfg.time || "07:00"}` : "Off — flip it on when you're ready";
    $("wake-toggle").classList.toggle("on", !!wakeCfg.enabled);
  } catch (e) { $("wake-detail").textContent = "Couldn't read the schedule"; }
}
$("wake-toggle").onclick = async () => {
  wakeCfg.enabled = !wakeCfg.enabled;
  try { wakeCfg = await jpost("/api/morning/wake", { enabled: wakeCfg.enabled }); } catch (e) {}
  loadWake();
};
$("btn-assembly").onclick = async () => {
  const b = $("btn-assembly");
  b.disabled = true;
  $("assembly-status").textContent = "Assembly running — waking the screen, opening BRINA…";
  try {
    await jpost("/api/morning/start");
    $("assembly-status").textContent = "She's on it — listen for the greeting, then the brief.";
  } catch (e) {
    $("assembly-status").textContent = "Couldn't start the assembly — is the server running?";
  }
  setTimeout(() => { b.disabled = false; }, 4000);
};
loadWake();

/* --- Room modes --- */
document.querySelectorAll("#modes button").forEach((btn) => {
  btn.onclick = async () => {
    try { await jpost(`/api/room-modes/${btn.dataset.mode}/activate`); } catch (e) {}
    pollMode();
  };
});
async function pollMode() {
  try {
    const s = await jget("/api/room-modes/status");
    document.querySelectorAll("#modes button").forEach((b) =>
      b.classList.toggle("active", b.dataset.mode === s.mode));
    $("stage-line").textContent = s.line || "";
  } catch (e) {}
}
pollMode(); setInterval(pollMode, 4000);

/* --- Music --- */
let speakerId = null;
async function findSpeaker() {
  try {
    const devs = await jget("/api/devices");
    const sp = devs.find((d) => d.type === "speaker");
    if (sp) speakerId = sp.id;
  } catch (e) {}
}
findSpeaker();
$("btn-play").onclick = () => jpost("/api/screen/remote", { key: "playpause" }).catch(() => {});
$("btn-next").onclick = () => jpost("/api/screen/remote", { key: "next" }).catch(() => {});
$("btn-prev").onclick = () => jpost("/api/screen/remote", { key: "prev" }).catch(() => {});
let volTimer = null;
$("volume").oninput = () => {
  clearTimeout(volTimer);
  volTimer = setTimeout(() => {
    if (speakerId) jpost(`/api/devices/${speakerId}/volume`, { volume: Number($("volume").value) }).catch(() => {});
  }, 250);
};
async function pollMorning() {
  try {
    const d = await jget("/api/morning");
    const np = d.now_playing;
    $("np-line").textContent = np && np.title ? `♪ ${np.title}${np.artist ? " — " + np.artist : ""}` : "Nothing playing";
    if (np && typeof np.volume === "number" && document.activeElement !== $("volume")) $("volume").value = np.volume;
    const p = d.workout_progress || { done: 0, total: 0 };
    $("workout-line").textContent = p.total ? `${p.done} of ${p.total} morning exercises done` : "No workout list set yet";
  } catch (e) {}
}
pollMorning(); setInterval(pollMorning, 15000);

/* --- Workout summary --- */
$("btn-summary").onclick = async () => {
  try {
    const r = await jpost("/api/workout/summary");
    $("workout-line").textContent = r.text;
  } catch (e) {}
};

/* --- Roku --- */
$("btn-roku-home").onclick = () => jpost("/api/roku/keypress", { key: "Home" }).catch(() => {});
$("btn-roku-launch").onclick = () => jpost("/api/roku/launch", { app_id: "dev" }).catch(() => {});
$("btn-face-up").onclick = () => jpost("/api/roku/keypress", { key: "Up" }).catch(() => {});
$("btn-face-down").onclick = () => jpost("/api/roku/keypress", { key: "Down" }).catch(() => {});

/* --- Ask BRINA --- */
async function askStatus() {
  try {
    const s = await jget("/api/ask/status");
    $("ask-status").textContent = !s.enabled
      ? "Brain layer not enabled on the server — direct commands below still work."
      : s.healthy ? "Brain online · llama3.1:8b · local only"
      : "Brain offline — is Ollama running on the Mac?";
  } catch (e) {}
}
askStatus();
async function doAsk() {
  const text = $("ask-input").value.trim();
  if (!text) return;
  $("ask-reply").textContent = "…";
  try {
    const r = await jpost("/api/ask", { text });
    $("ask-reply").textContent = r.reply || "";
    $("ask-input").value = "";
  } catch (e) {
    $("ask-reply").textContent = "Couldn't reach BRINA.";
  }
}
$("ask-btn").onclick = doAsk;
$("ask-input").addEventListener("keydown", (e) => { if (e.key === "Enter") doAsk(); });
