// BRINA app -- two views: Standby (power on) and Control (the room).
// Vanilla JS, no framework; talks only to the FastAPI backend.
const $ = (id) => document.getElementById(id);

async function api(path, options = {}) {
  const r = await fetch(path, { headers: { "Content-Type": "application/json" }, ...options });
  if (!r.ok) throw new Error(`${path} -> ${r.status}`);
  return r.json();
}

function showError(e) {
  const el = $("error");
  if (el) el.textContent = e ? `Something failed: ${e.message}` : "";
}

/* ---------------- views ---------------- */
function showView(name) {
  const standby = $("view-standby"), control = $("view-control");
  if (name === "control") {
    standby.classList.add("hidden"); control.classList.remove("hidden");
    sessionStorage.setItem("brina_on", "1");
  } else {
    control.classList.add("hidden"); standby.classList.remove("hidden");
    sessionStorage.removeItem("brina_on");
  }
}

async function powerOn() {
  const btn = $("power-on");
  btn.classList.add("waking");
  $("standby-status").textContent = "Waking up…";
  try {
    // The chime + her greeting happen on the speaker; the view
    // flips right away so the app never feels like it's waiting.
    api("/api/system/activate", { method: "POST" }).catch(() => {});
    showView("control");
    await render();
    loadBrief();
    loadNews();
    loadRoku();
  } finally {
    btn.classList.remove("waking");
    $("standby-status").textContent = "System off";
  }
}

async function powerOff() {
  try { await api("/api/room-modes/off/activate", { method: "POST" }); } catch (e) { /* still go to standby */ }
  showView("standby");
}

/* ---------------- speakers / lights ---------------- */
async function speaker(id, action, body) {
  try {
    showError(null);
    if (action === "volume") await api(`/api/speakers/${encodeURIComponent(id)}/volume`,
      { method: "PUT", body: JSON.stringify(body) });
    else await api(`/api/speakers/${encodeURIComponent(id)}/${action}`, { method: "POST" });
    await render();
  } catch (e) { showError(e); }
}

async function setLight(id, body) {
  try {
    showError(null);
    await api(`/api/lights/${encodeURIComponent(id)}/state`,
      { method: "PUT", body: JSON.stringify(body) });
    await render();
  } catch (e) { showError(e); }
}

function speakerCard(d) {
  const el = document.createElement("div"); el.className = "np";
  const top = document.createElement("div"); top.className = "np-top";
  const info = document.createElement("div"); info.className = "np-info";
  const name = document.createElement("div"); name.className = "np-name"; name.textContent = d.name;
  const track = document.createElement("div"); track.className = "np-track";
  track.textContent = d.speaker.current_track || (d.speaker.playing ? "Playing" : "Paused");
  info.append(name, track);
  if (d.speaker.artist) {
    const sub = document.createElement("div"); sub.className = "np-artist";
    sub.textContent = d.speaker.album
      ? `${d.speaker.artist} \u00b7 ${d.speaker.album}` : d.speaker.artist;
    info.append(sub);
  }
  if (d.speaker.art_uri) {
    const art = document.createElement("img");
    art.className = "np-art"; art.src = d.speaker.art_uri; art.alt = "";
    top.append(art);
  }
  const btn = document.createElement("button"); btn.className = "transport";
  btn.textContent = d.speaker.playing ? "❚❚" : "▶";
  btn.setAttribute("aria-label", d.speaker.playing ? "Pause" : "Play");
  btn.onclick = () => speaker(d.id, d.speaker.playing ? "pause" : "play");
  top.append(info, btn);
  const volRow = document.createElement("div"); volRow.className = "np-volume";
  const vlabel = document.createElement("span"); vlabel.className = "vol-label";
  vlabel.textContent = `Volume ${d.speaker.volume}`;
  const slider = document.createElement("input");
  slider.type = "range"; slider.min = 0; slider.max = 100; slider.value = d.speaker.volume;
  slider.setAttribute("aria-label", `${d.name} volume`);
  slider.oninput = () => { vlabel.textContent = `Volume ${slider.value}`; };
  slider.onchange = () => speaker(d.id, "volume", { volume: Number(slider.value) });
  volRow.append(vlabel, slider);
  el.append(top, volRow);
  return el;
}

function lightTile(d) {
  const el = document.createElement("button");
  el.className = "tile light-tile" + (d.light.on ? " active" : "");
  el.innerHTML = `<span class="icon">${d.light.on ? "💡" : "🌑"}</span>
    <span><span class="label">${d.name}</span>
    <span class="sub">${d.light.on ? `On · ${d.light.brightness}%` : "Off"}</span></span>`;
  el.onclick = () => setLight(d.id, { on: !d.light.on });
  return el;
}

/* ---------------- modes ---------------- */
const MODE_ICONS = { work: "💼", relax: "🌙", workout: "💪", sleep: "🌧️", off: "⏻" };
const MODE_SUBS = {
  work: "Focus · Roku off · she asks about music",
  relax: "Playlist · Roku on · volume 28",
  workout: "Rap playlist · volume 35",
  sleep: "Rain only · volume 15",
  off: "Everything stops",
};
let activeMode = null;

async function activateRoomMode(name) {
  try {
    showError(null);
    activeMode = name;
    // Light the tapped tile immediately -- waiting on a full
    // re-render to show the tap landed was the "button loading"
    // lag he felt (Nov 3, 2026).
    document.querySelectorAll("#room-modes .tile").forEach(t => {
      t.classList.toggle("active", t.dataset.name === name);
      t.classList.toggle("engaging", t.dataset.name === name);
    });
    watchModeStatus(name);
    const plan = await api(`/api/room-modes/${name}/activate`, { method: "POST" });
    const steps = $("manual-steps");
    steps.replaceChildren(...plan.manual_steps.map(step => {
      const li = document.createElement("li");
      const box = document.createElement("input");
      box.type = "checkbox"; box.setAttribute("aria-label", step);
      const span = document.createElement("span"); span.textContent = step;
      li.append(box, span);
      return li;
    }));
    $("steps-card").classList.toggle("hidden", plan.manual_steps.length === 0);
    const slot = $("ask-slot");
    slot.replaceChildren();
    if (plan.ask === "work_music") {
      const card = document.createElement("div"); card.className = "ask-card";
      const q = document.createElement("p"); q.className = "ask-q";
      q.textContent = "BRINA asked: light music in the background?";
      const row = document.createElement("div"); row.className = "ask-row-btns";
      const yes = document.createElement("button"); yes.className = "btn btn-gold"; yes.textContent = "Yes, music";
      const no = document.createElement("button"); no.className = "btn btn-ghost"; no.textContent = "Not now";
      const answer = async (a) => {
        try {
          await api("/api/room-modes/work/answer",
            { method: "POST", body: JSON.stringify({ answer: a }) });
          q.textContent = a === "yes" ? "Music on, down at 10. Enjoy." : "Quiet it is.";
          row.remove();
          setTimeout(() => render().catch(() => {}), 4000);
        } catch (e) { showError(e); }
      };
      yes.onclick = () => answer("yes");
      no.onclick = () => answer("no");
      row.append(yes, no);
      card.append(q, row);
      slot.appendChild(card);
    }
    // Now Playing re-renders when the status watcher reports
    // the room is ready -- with the sound, not on a blind timer.
  } catch (e) { showError(e); }
}

async function render() {
  const [health, devices, modes] = await Promise.all([
    api("/api/health"), api("/api/devices"), api("/api/room-modes")]);
  $("mode").textContent = `${health.mode} · ${health.adapters.join(", ")}`;
  $("room-modes").replaceChildren(...modes.map(m => {
    const b = document.createElement("button");
    b.dataset.name = m.name;
    b.className = "tile" + (m.name === activeMode ? " active" : "");
    b.innerHTML = `<span class="icon">${MODE_ICONS[m.name] || "✦"}</span>
      <span><span class="label">${m.label}</span>
      <span class="sub">${MODE_SUBS[m.name] || ""}</span></span>`;
    b.onclick = () => activateRoomMode(m.name);
    return b;
  }));
  $("speakers").replaceChildren(
    ...devices.filter(d => d.type === "speaker").map(speakerCard));
  const lights = devices.filter(d => d.type === "light");
  $("lights-section").classList.toggle("hidden", lights.length === 0);
  $("lights").replaceChildren(...lights.map(lightTile));
}

/* ---------------- brief panel ---------------- */
async function loadBrief() {
  try {
    const b = await api("/api/brief");
    $("brief-date").textContent = b.date;
    if (b.weather) {
      const w = b.weather;
      $("brief-weather").textContent =
        `${w.temp}° and ${w.sky} · high ${w.high}°, low ${w.low}°` +
        (w.rain_pct != null ? ` · ${w.rain_pct}% rain` : "");
    }
    const fx = $("brief-fixtures");
    fx.replaceChildren(...(b.fixtures.length ? b.fixtures : []).map(f => {
      const li = document.createElement("li");
      const teams = document.createElement("span");
      teams.className = "fx-teams" + (f.tier === "mine" ? " fx-mine" : "");
      teams.textContent = `${f.away} at ${f.home}${f.label ? " · " + f.label : ""}`;
      const meta = document.createElement("span"); meta.className = "fx-meta";
      meta.textContent = `${f.league} · ${f.time}`;
      li.append(teams, meta);
      return li;
    }));
    if (!b.fixtures.length) {
      const li = document.createElement("li");
      li.innerHTML = `<span class="fx-teams" style="color:var(--dim)">No Knicks, Chelsea, or big games today</span>`;
      fx.appendChild(li);
    }
    const cal = $("brief-calendar");
    cal.replaceChildren(...(b.calendar || []).map(line => {
      const li = document.createElement("li"); li.textContent = line; return li;
    }));
  } catch (e) { /* the panel just stays quiet */ }
}

/* ---------------- team news ---------------- */
async function loadNews() {
  const box = $("team-news");
  if (!box) return;
  try {
    const data = await api("/api/news");
    box.replaceChildren();
    let any = false;
    for (const [team, items] of Object.entries(data)) {
      if (!items || !items.length) continue;
      any = true;
      const head = document.createElement("div");
      head.className = "news-team"; head.textContent = team;
      box.append(head);
      for (const a of items) {
        const row = document.createElement("a");
        row.className = "news-item"; row.href = a.link || "#";
        row.target = "_blank"; row.rel = "noopener";
        const h = document.createElement("span");
        h.className = "news-head"; h.textContent = a.headline;
        row.append(h);
        if (a.description) {
          const d = document.createElement("span");
          d.className = "news-desc"; d.textContent = a.description;
          row.append(d);
        }
        box.append(row);
      }
    }
    if (!any) {
      const p = document.createElement("p");
      p.className = "news-empty"; p.textContent = "No headlines right now.";
      box.append(p);
    }
  } catch (e) { /* headlines are a bonus; stay quiet */ }
}

/* ------------- mode choreography -------------
   Polls the server's live stage (speaking -> music/rain ->
   ready) so the screen narrates the ~3s the room needs:
   her line appears as a subtitle while she says it, then
   "starting the music", then the tile settles exactly when
   the sound lands. The tap is instant; the wait is designed. */
let statusTimer = null;
function watchModeStatus(name) {
  const el = $("mode-status");
  const tiles = () => document.querySelectorAll("#room-modes .tile");
  const show = (txt) => {
    el.textContent = txt;
    el.classList.toggle("hidden", !txt);
  };
  show("BRINA is on it\u2026");
  clearInterval(statusTimer);
  const started = Date.now();
  const finish = () => {
    clearInterval(statusTimer);
    tiles().forEach(t => t.classList.remove("engaging"));
    show("");
  };
  let rainSince = null;
  statusTimer = setInterval(async () => {
    if (Date.now() - started > 30000) { finish(); render().catch(() => {}); return; }
    try {
      const st = await api("/api/room-modes/status");
      if (st.mode && st.mode !== name) return;
      if (st.stage === "rain") {
        // Rain "ready" only lands when the 30-min fade ends;
        // a steady rain stage IS the room being ready.
        if (!rainSince) rainSince = Date.now();
        if (Date.now() - rainSince > 1500) { finish(); render().catch(() => {}); return; }
      }
      if (st.stage === "speaking") show(`\u201C${st.detail}\u201D`);
      else if (st.stage === "music") show("Starting the music\u2026");
      else if (st.stage === "rain") show("Rain starting\u2026");
      else if (st.stage === "error") { show(`\u26A0 ${st.detail}`); clearInterval(statusTimer); tiles().forEach(t => t.classList.remove("engaging")); }
      else if (st.stage === "ready") { finish(); render().catch(() => {}); }
    } catch (e) { /* a missed poll is not an error worth showing */ }
  }, 350);
}

/* ---------------- Roku (Session 5) ----------------
   The Screen card: BRINA's hand on the Roku's power. Off is
   the fix for the monitor squatting on the fish screensaver --
   kill the Roku's signal and auto-detection falls back to the
   laptop on HDMI 1. */
async function loadRoku() {
  const sec = $("roku-section");
  if (!sec) return;
  try {
    const st = await api("/api/roku/status");
    sec.classList.toggle("hidden", !st.configured);
    if (!st.configured) return;
    $("roku-state").textContent = !st.reachable
      ? "Not answering on the network"
      : st.on ? "On · showing on the big screen" : "Off · the laptop owns the screen";
  } catch (e) { /* the card just stays hidden/quiet */ }
}

async function rokuTap(path, body, note) {
  try {
    showError(null);
    $("roku-note").textContent = "Sending…";
    await api(path, { method: "POST", body: JSON.stringify(body) });
    $("roku-note").textContent = note;
    setTimeout(loadRoku, 1200);
  } catch (e) { showError(e); $("roku-note").textContent = "That didn't land — check the Roku is awake on the same WiFi."; }
}

$("roku-on").onclick = () => rokuTap("/api/roku/power", { state: "on" }, "Roku waking up.");
$("roku-off").onclick = () => rokuTap("/api/roku/power", { state: "off" }, "Roku off — watch the monitor fall back to your laptop.");
$("roku-home").onclick = () => rokuTap("/api/roku/keypress", { key: "Home" }, "Home sent.");
$("roku-play").onclick = () => rokuTap("/api/roku/keypress", { key: "Play" }, "Play / pause sent.");

/* ---------------- boot ---------------- */
$("power-on").onclick = powerOn;
$("power-off").onclick = powerOff;
$("brief-speak").onclick = async () => {
  try { await api("/api/brief/speak", { method: "POST" }); } catch (e) { showError(e); }
};
setInterval(() => {
  if (!$("view-control").classList.contains("hidden")) {
    loadBrief();
    loadNews();
    loadRoku();
  }
}, 10 * 60 * 1000);

/* --- Ask BRINA (dashboard, OLLAMA-PLAN.md) --- */
(function () {
  const slot = document.getElementById("ask-slot");
  if (!slot) return;
  slot.innerHTML =
    '<div class="card" style="margin-top:12px"><h3 class="card-title">Ask BRINA</h3>' +
    '<div style="display:flex;gap:8px">' +
    '<input id="ask-input-d" type="text" autocomplete="off" ' +
    'placeholder="make it cozy · gym music · is it gonna rain?" ' +
    'style="flex:1;min-height:44px;border-radius:10px;padding:0 12px;font-size:15px">' +
    '<button id="ask-btn-d" class="tile" style="min-height:44px;padding:0 18px">Ask</button></div>' +
    '<p id="ask-reply-d" class="mode-status hidden" aria-live="polite"></p></div>';
  const input = document.getElementById("ask-input-d");
  const reply = document.getElementById("ask-reply-d");
  async function go() {
    const text = input.value.trim();
    if (!text) return;
    reply.classList.remove("hidden");
    reply.textContent = "…";
    try {
      const r = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      const data = await r.json();
      reply.textContent = data.reply || "";
      input.value = "";
    } catch (e) {
      reply.textContent = "Couldn't reach BRINA.";
    }
  }
  document.getElementById("ask-btn-d").onclick = go;
  input.addEventListener("keydown", (e) => { if (e.key === "Enter") go(); });
})();
