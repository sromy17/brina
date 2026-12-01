/* BRINA Ambient Console v3 -- a poster that rearranges
   itself around what matters now (the JARVIS rule):
     live game > his game today > music (poster) > the day.
   Zones with no data collapse; nothing sits in an empty
   box. Display-only; links stay clickable. */
const $ = (id) => document.getElementById(id);
const store = { brief: null, scores: [], playing: null, mode: "" };

async function getJSON(path) {
  const r = await fetch(path);
  if (!r.ok) throw new Error(path);
  return r.json();
}

function tickClock() {
  const now = new Date();
  $("clock").textContent = now.toLocaleTimeString("en-US",
    { hour: "numeric", minute: "2-digit" }).replace(/\s?[AP]M/i, "");
  $("dateline").textContent = now.toLocaleDateString("en-US",
    { weekday: "long", month: "long", day: "numeric" });
}

function greet() {
  const h = new Date().getHours();
  return h < 5 ? "Still up" : h < 12 ? "Good morning" : h < 17 ? "Good afternoon" : "Good evening";
}

let stageKey = "";
function setStage(key, { kicker, title, big, sub, art }) {
  if (key === stageKey) return;
  stageKey = key;
  const stage = $("stage");
  stage.classList.remove("swap"); void stage.offsetWidth; stage.classList.add("swap");
  $("stage-kicker").textContent = kicker || "";
  $("stage-title").textContent = title || "";
  $("stage-big").textContent = big || "";
  $("stage-sub").textContent = sub || "";
  const img = $("stage-art");
  if (art) { img.src = art; img.classList.remove("hidden"); }
  else img.classList.add("hidden");
}

function renderStage() {
  const games = store.scores || [];
  const live = games.find(g => g.state === "in" && g.mine) || games.find(g => g.state === "in");
  if (live) {
    setStage("live" + live.home + live.home_score, {
      kicker: (live.label || live.league) + " · Live",
      title: `${live.away} at ${live.home}`,
      big: `${live.away_score} — ${live.home_score}`,
      sub: live.detail + (live.clock ? ` · ${live.clock}` : ""),
    });
    return;
  }
  const mine = games.find(g => g.mine && g.state === "pre");
  if (mine) {
    setStage("pre" + mine.home, {
      kicker: (mine.label || mine.league) + " · Today",
      title: `${mine.away} at ${mine.home}`,
      big: mine.time_label,
      sub: "Your game today — the score takes this stage when it starts.",
    });
    return;
  }
  const sp = store.playing;
  if (sp && sp.playing && sp.current_track) {
    setStage("music" + sp.current_track, {
      kicker: "Now Playing",
      title: sp.current_track,
      big: sp.artist || "",
      sub: "Playing in the Bedroom",
      art: sp.art_uri || null,
    });
    return;
  }
  const b = store.brief || {};
  const cal = (b.calendar || [])[0];
  setStage("day" + (cal || ""), {
    kicker: "The Day",
    title: greet() + ", Shravan",
    big: b.weather ? `${b.weather.temp}° and ${b.weather.sky}` : "",
    sub: cal ? `Next up: ${cal}` : "Nothing scheduled — the day is yours.",
  });
}

async function refreshBrief() {
  try {
    const b = await getJSON("/api/brief");
    store.brief = b;
    if (b.weather) $("weather-chip").textContent = `${b.weather.temp}° · ${b.weather.sky}`;
    if (b.weather) $("dayline").textContent =
      `High ${b.weather.high}°, low ${b.weather.low}° in Durham. Rain chance ${b.weather.rain_pct}%.`;
    const cal = b.calendar || [];
    $("next-body").textContent = cal.length ? cal[0] : "A clear runway";
    $("next-sub").textContent = cal.length > 1 ? `Then: ${cal[1]}` : (cal.length ? "" : "Nothing on the calendar feed");
    renderStage();
  } catch (e) { /* ambient: keep the last frame */ }
}

async function refreshScores() {
  try {
    store.scores = await getJSON("/api/scores");
    const games = store.scores;
    $("strip-games").classList.toggle("hidden", games.length === 0);
    $("games-list").replaceChildren(...games.map(g => {
      const li = document.createElement("li");
      const score = (g.home_score || g.away_score) ? ` — ${g.away_score}–${g.home_score}` : "";
      const when = g.state === "in" ? (g.detail || "Live") : g.state === "post" ? "Final" : g.time_label;
      li.innerHTML = `<span class="when">${when}</span>${g.away} @ ${g.home}${score}`;
      return li;
    }));
    renderStage();
  } catch (e) { /* keep last frame */ }
}

async function refreshPlaying() {
  try {
    const [devices, status] = await Promise.all([
      getJSON("/api/devices"), getJSON("/api/room-modes/status")]);
    const dev = devices.find(d => d.type === "speaker");
    store.playing = dev ? dev.speaker : null;
    store.mode = (status && status.mode) || "";
    $("mode-text").textContent = store.mode ? store.mode : "Ready";
    renderStage();
  } catch (e) { /* keep last frame */ }
}

async function refreshMarkets() {
  try {
    const qs = await getJSON("/api/markets");
    $("mod-etf").classList.toggle("hidden", qs.length === 0);
    $("mkt-list").replaceChildren(...qs.map(q => {
      const row = document.createElement("div"); row.className = "mkt-row";
      const cls = q.pct > 0 ? "up" : q.pct < 0 ? "down" : "";
      const arrow = q.pct > 0 ? "▲" : q.pct < 0 ? "▼" : "•";
      row.innerHTML = `<span class="sym">${q.symbol}</span><span>$${q.price.toLocaleString()} ` +
        `<span class="${cls}">${arrow} ${Math.abs(q.pct).toFixed(2)}%</span></span>`;
      return row;
    }));
  } catch (e) { /* keep last frame */ }
}

async function refreshNews() {
  try {
    const data = await getJSON("/api/news");
    const wrap = $("teams-news");
    wrap.replaceChildren();
    let any = false;
    for (const [team, items] of Object.entries(data || {})) {
      const withText = (items || []).filter(it => (it.headline || "").trim());
      if (!withText.length) continue;
      any = true;
      const h = document.createElement("div"); h.className = "team-name"; h.textContent = team;
      wrap.append(h);
      withText.slice(0, 2).forEach(it => {
        const a = document.createElement("a");
        a.className = "headline"; a.textContent = it.headline;
        if (it.link) { a.href = it.link; a.target = "_blank"; a.rel = "noopener"; }
        wrap.append(a);
      });
    }
    $("mod-teams").classList.toggle("hidden", !any);
  } catch (e) { /* keep last frame */ }
}

async function refreshTech() {
  try {
    const items = await getJSON("/api/tech");
    $("tech-list").replaceChildren(...items.slice(0, 6).map((it, i) => {
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = it.url; a.target = "_blank"; a.rel = "noopener"; a.textContent = it.title;
      const idx = document.createElement("span"); idx.className = "idx";
      idx.textContent = String(i + 1).padStart(2, "0");
      li.append(idx, a); return li;
    }));
  } catch (e) { /* keep last frame */ }
}

/* --- scene phase (the aurora re-lights across the day;
   all motion lives in CSS) --- */
(function scene() {
  function phase() {
    const h = new Date().getHours();
    const p = h >= 5 && h < 9 ? "dawn" : h >= 9 && h < 17 ? "day"
      : h >= 17 && h < 21 ? "dusk" : "night";
    document.body.dataset.phase = p;
    document.body.classList.toggle("night", p === "night");
  }
  phase(); setInterval(phase, 60000);
})();

tickClock(); setInterval(tickClock, 1000);
refreshBrief(); refreshScores(); refreshPlaying(); refreshMarkets(); refreshNews(); refreshTech();
setInterval(refreshScores, 20000);
setInterval(refreshPlaying, 15000);
setInterval(refreshBrief, 300000);
setInterval(refreshMarkets, 300000);
setInterval(refreshNews, 300000);
setInterval(refreshTech, 300000);
