/* BRINA Morning Mode page -- renders /api/morning.
   Display + tap-through workout checks (local only in v1;
   camera counting is a later layer). Refreshes every 60s. */
const $ = (id) => document.getElementById(id);

async function getJSON(path) {
  const r = await fetch(path);
  if (!r.ok) throw new Error(path);
  return r.json();
}

function tickClock() {
  const now = new Date();
  $("clock").textContent = now.toLocaleTimeString("en-US",
    { hour: "numeric", minute: "2-digit" }).replace(/\s?[AP]M/i, "");
}

function sparkSVG(spark, up) {
  if (!spark || spark.length < 2) return "";
  const w = 74, h = 22, min = Math.min(...spark), max = Math.max(...spark);
  const rng = (max - min) || 1;
  const pts = spark.map((v, i) =>
    `${(i / (spark.length - 1) * w).toFixed(1)},${(h - 3 - (v - min) / rng * (h - 6)).toFixed(1)}`).join(" ");
  return `<svg width="${w}" height="${h}"><polyline points="${pts}" fill="none" stroke="${up ? "#7fd08c" : "#e08a7f"}" stroke-width="1.6"/></svg>`;
}

async function toggleWorkout(w) {
  try {
    await fetch("/api/workout/complete", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: w.name, done: !w.done }),
    });
  } catch (e) { /* the refresh below shows the true state */ }
  refresh();
}

function renderWorkouts(list, progress) {
  const ul = $("workouts");
  ul.replaceChildren(...list.map((w) => {
    const li = document.createElement("li");
    if (w.done) li.className = "done";
    li.innerHTML = `<span class="box">✓</span><span class="wname">${w.name}</span><span class="wdetail">${w.detail}</span>`;
    li.onclick = () => toggleWorkout(w);
    return li;
  }));
  const p = progress || { done: 0, total: list.length };
  $("workout-count").innerHTML = list.length
    ? `${p.done} of ${p.total} done · <a href="/workout" style="color:var(--gold)">Open the camera workout →</a>`
    : "";
}

async function refresh() {
  try {
    const d = await getJSON("/api/morning");
    $("dateline").textContent = d.date;
    $("greeting").textContent = `${d.greeting}, ${d.name}`;
    const w = d.weather;
    $("dayline").textContent = w ? `Here's your morning — ${w.sky} in Durham.` : "Here's your morning.";
    $("w-temp").textContent = w ? `${w.temp}°` : "—";
    $("w-detail").textContent = w
      ? `High ${w.high}° · Low ${w.low}° · Rain ${w.rain_pct}%` : "";

    const ms = d.meetings || [];
    $("meetings-src").textContent =
      d.meetings_source === "fallback" ? "(from your hard-coded list)" :
      d.meetings_source === "calendar" ? "(Google Calendar)" : "";
    $("meetings-empty").classList.toggle("hidden", ms.length > 0);
    $("meetings").replaceChildren(...ms.map(m => {
      const li = document.createElement("li");
      li.innerHTML = `<span class="t">${m.time || ""}</span><span>${m.title}</span>`;
      return li;
    }));

    renderWorkouts(d.workouts || [], d.workout_progress);

    $("markets").replaceChildren(...(d.markets || []).map(q => {
      const row = document.createElement("div"); row.className = "mkt-row";
      const cls = q.change_pct > 0 ? "up" : q.change_pct < 0 ? "down" : "";
      const arrow = q.change_pct > 0 ? "▲" : q.change_pct < 0 ? "▼" : "•";
      row.innerHTML = `<span class="sym">${q.symbol}</span>${sparkSVG(q.spark, q.change_pct >= 0)}` +
        `<span>$${q.price.toLocaleString()} <span class="${cls}">${arrow} ${Math.abs(q.change_pct).toFixed(2)}%</span></span>`;
      return row;
    }));

    const sc = (d.sports || {}).scores || [];
    $("scores").replaceChildren(...sc.map(g => {
      const li = document.createElement("li");
      const score = (g.home_score || g.away_score) ? ` — ${g.away_score}–${g.home_score}` : "";
      const when = g.state === "in" ? (g.detail || "Live") : g.state === "post" ? "Final" : (g.time || "");
      li.innerHTML = `<span class="t">${when}</span><span>${g.away} @ ${g.home}${score}</span>`;
      return li;
    }));
    $("headlines").replaceChildren(...((d.sports || {}).headlines || []).map(h => {
      const a = document.createElement("a");
      a.className = "headline"; a.innerHTML = `<b>${h.team}</b>${h.headline}`;
      if (h.link) { a.href = h.link; a.target = "_blank"; a.rel = "noopener"; }
      return a;
    }));

    $("tech").replaceChildren(...(d.tech || []).map((t, i) => {
      const li = document.createElement("li");
      li.innerHTML = `<span class="idx">${String(i + 1).padStart(2, "0")}</span>`;
      const a = document.createElement("a");
      a.href = t.url; a.target = "_blank"; a.rel = "noopener"; a.textContent = t.title;
      li.append(a); return li;
    }));

    $("activity").replaceChildren(...(d.activity || []).map(c => {
      const li = document.createElement("li");
      const mins = c.when ? Math.max(1, Math.round((Date.now() - new Date(c.when)) / 60000)) : null;
      const ago = mins == null ? "" : mins < 60 ? mins + "m" : mins < 1440 ? Math.round(mins / 60) + "h" : Math.round(mins / 1440) + "d";
      const r = document.createElement("span"); r.className = "repo"; r.textContent = c.repo;
      const m2 = document.createElement("span"); m2.className = "cmsg"; m2.textContent = c.message;
      const a = document.createElement("span"); a.className = "ago"; a.textContent = ago;
      li.append(r, m2, a); return li;
    }));

    const np = d.now_playing;
    $("np-line").textContent = np && np.title
      ? `♪ ${np.title}${np.artist ? " — " + np.artist : ""}` : "";
  } catch (e) { /* ambient: keep the last frame */ }
}

tickClock(); setInterval(tickClock, 1000);
refresh(); setInterval(refresh, 60000);
