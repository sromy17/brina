/* BRINA camera workout (Dec 1, 2026) -- the Fitness Coach.
   MediaPipe Pose in the browser counts reps from joint
   angles (rep_counter.js, unit-tested); the phone counts
   OUT LOUD (his law), sets post to the server so every
   surface agrees, a 30s rest timer runs between sets, and
   Finish makes BRINA speak the summary on the Sonos.
   Exercises the camera can't judge (floor PT work) get a
   big tap button instead -- tracking never dead-ends. */
const $ = (id) => document.getElementById(id);
const { angleDeg, createCounter } = window.RepCounterLib;

const KINDS = {
  pushup: { joints: [[11, 13, 15], [12, 14, 16]], down: 100, up: 155 },
  squat: { joints: [[23, 25, 27], [24, 26, 28]], down: 110, up: 160 },
  crunch: { joints: [[11, 23, 25], [12, 24, 26]], down: 115, up: 150 },
};
function kindFor(name) {
  const n = name.toLowerCase();
  if (n.includes("push")) return "pushup";
  if (n.includes("squat")) return "squat";
  if (n.includes("crunch") || n.includes("sit")) return "crunch";
  return null;
}
function parseTarget(detail) {
  const m = /(\d+)\s*x\s*(\d+)/.exec(detail || "");
  return m ? { sets: Number(m[1]), reps: Number(m[2]) } : { sets: 1, reps: 10 };
}
async function jget(p) { const r = await fetch(p); if (!r.ok) throw new Error(p); return r.json(); }
async function jpost(p, b) {
  const r = await fetch(p, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(b || {}) });
  if (!r.ok) throw new Error(p);
  return r.json();
}
function speak(text) {
  try {
    const u = new SpeechSynthesisUtterance(String(text));
    u.rate = 1.05;
    speechSynthesis.cancel();
    speechSynthesis.speak(u);
  } catch (e) {}
}

let workouts = [];
let S = null; // session
let pose = null, camera = null, gotFrames = false;

async function loadPicker() {
  const d = await jget("/api/morning");
  workouts = d.workouts || [];
  const p = d.workout_progress || { done: 0, total: workouts.length };
  $("wo-progress").textContent = `${p.done}/${p.total} done`;
  const box = $("picker");
  box.replaceChildren(...workouts.map((w) => {
    const b = document.createElement("button");
    b.className = "pick" + (w.done ? " done" : "");
    const kind = kindFor(w.name);
    b.innerHTML = `<span class="ptag">${kind ? "CAMERA" : "TAP"}</span>` +
      `<div class="pname">${w.name}</div><div class="pdetail">${w.detail}</div>`;
    b.onclick = () => startExercise(w);
    return b;
  }));
  if (!workouts.length) box.innerHTML = '<div class="pick">No workout list yet — it lives in morning_config.json</div>';
  // Automation (Dec 1, 2026): opening this page starts the
  // next unfinished exercise by itself -- no tapping through.
  const next = workouts.find((x) => !x.done);
  if (next) setTimeout(() => startExercise(next), 350);
}

function startExercise(w) {
  const kind = kindFor(w.name);
  const t = parseTarget(w.detail);
  S = { name: w.name, kind, sets: t.sets, target: t.reps, set: 1, reps: 0,
        counter: kind ? createCounter(KINDS[kind].down, KINDS[kind].up) : null,
        resting: false };
  $("picker").classList.add("hidden");
  $("stage").classList.remove("hidden");
  $("hud-ex").textContent = w.name;
  $("hud-target").textContent = t.reps;
  updateHud();
  $("status").textContent = kind
    ? "Prop the phone so your whole body is in frame — she'll count out loud."
    : "Tap the big button for each rep — she'll count out loud.";
  $("btn-tap").classList.toggle("hidden", !!kind);
  $("cam-fallback").classList.toggle("hidden", !!kind);
  if (kind) startCamera();
}

function updateHud() {
  $("hud-reps").textContent = S ? S.reps : 0;
  $("hud-set").textContent = S ? `Set ${S.set} of ${S.sets}` : "";
}

function registerRep() {
  if (!S || S.resting) return;
  S.reps++;
  updateHud();
  speak(S.reps);
  if (S.reps >= S.target) setComplete();
}

async function setComplete() {
  if (!S) return;
  const doneSet = S.set, reps = S.reps;
  try { await jpost("/api/workout/camera", { exercise: S.name, reps }); } catch (e) {}
  if (doneSet >= S.sets) {
    speak(`${S.name} complete. Nice work.`);
    $("status").textContent = `${S.name} complete — logged. Pick another, or Finish for the summary.`;
    stopCamera();
    S = null;
    $("stage").classList.add("hidden");
    $("picker").classList.remove("hidden");
    loadPicker();
    return;
  }
  speak(`Set ${doneSet} done. Rest.`);
  S.resting = true;
  $("rest").classList.remove("hidden");
  let left = 30;
  $("rest-num").textContent = left;
  S.restTimer = setInterval(() => {
    left--;
    $("rest-num").textContent = Math.max(left, 0);
    if (left <= 0) endRest();
  }, 1000);
}
function endRest() {
  if (!S) return;
  clearInterval(S.restTimer);
  S.resting = false;
  S.set++;
  S.reps = 0;
  if (S.counter) S.counter.reset();
  $("rest").classList.add("hidden");
  updateHud();
  speak(`Set ${S.set}. Go.`);
}
$("btn-skip-rest").onclick = endRest;
$("btn-tap").onclick = registerRep;
$("btn-end-set").onclick = () => { if (S && !S.resting) setComplete(); };
$("btn-quit").onclick = () => {
  stopCamera();
  if (S) clearInterval(S.restTimer);
  S = null;
  $("stage").classList.add("hidden");
  $("rest").classList.add("hidden");
  $("picker").classList.remove("hidden");
  loadPicker();
};
$("btn-finish").onclick = async () => {
  stopCamera();
  try {
    const r = await jpost("/api/workout/summary");
    $("status").textContent = "BRINA is reading it on the Sonos: “" + r.text + "”";
    speak("Summary sent to BRINA.");
  } catch (e) {
    $("status").textContent = "Couldn't reach BRINA for the summary.";
  }
};

/* --- camera + pose ---
   Manual getUserMedia (not the MediaPipe Camera util) so a
   specific device can be chosen -- the monitor webcam on
   the Mac is the best seat in the room. The choice persists
   per browser. NOTE: browsers only allow camera access in a
   secure context -- on the Mac that's http://localhost:8000
   (the server runs there); a phone hitting the LAN address
   over plain http gets blocked by iOS/Android, which is
   what the tap fallback is for. */
let stream = null, rafId = null, sending = false;

async function listCameras() {
  try {
    const devs = await navigator.mediaDevices.enumerateDevices();
    const cams = devs.filter((d) => d.kind === "videoinput");
    const sel = $("cam-select");
    sel.replaceChildren(...cams.map((d, i) => {
      const o = document.createElement("option");
      o.value = d.deviceId;
      o.textContent = d.label || `Camera ${i + 1}`;
      return o;
    }));
    const saved = localStorage.getItem("brina-cam");
    if (saved && cams.some((d) => d.deviceId === saved)) sel.value = saved;
    $("cam-pick").style.display = cams.length ? "" : "none";
  } catch (e) { /* labels stay empty until permission lands */ }
}
$("cam-select").onchange = () => {
  localStorage.setItem("brina-cam", $("cam-select").value);
  if (S && S.kind) startCamera();
};

async function startCamera() {
  gotFrames = false;
  stopStream();
  try {
    pose = new Pose({ locateFile: (f) => `https://cdn.jsdelivr.net/npm/@mediapipe/pose/${f}` });
    pose.setOptions({ modelComplexity: 1, smoothLandmarks: true, minDetectionConfidence: 0.5, minTrackingConfidence: 0.5 });
    pose.onResults(onResults);
    const deviceId = $("cam-select").value || localStorage.getItem("brina-cam");
    const video = $("cam");
    stream = await navigator.mediaDevices.getUserMedia({
      audio: false,
      video: deviceId
        ? { deviceId: { exact: deviceId }, width: { ideal: 1280 }, height: { ideal: 720 } }
        : { facingMode: "user", width: { ideal: 1280 }, height: { ideal: 720 } },
    });
    video.srcObject = stream;
    await video.play();
    listCameras();
    const loop = async () => {
      if (!stream) return;
      if (!sending && video.readyState >= 2) {
        sending = true;
        try { await pose.send({ image: video }); } catch (e) {}
        sending = false;
      }
      rafId = requestAnimationFrame(loop);
    };
    loop();
    setTimeout(() => {
      if (!gotFrames) {
        $("cam-fallback").classList.remove("hidden");
        $("btn-tap").classList.remove("hidden");
        $("status").textContent = "Camera is taking its time — tap counting works right now.";
      }
    }, 7000);
  } catch (e) {
    $("cam-fallback").classList.remove("hidden");
    $("btn-tap").classList.remove("hidden");
    $("status").textContent = "Camera blocked here — on the Mac, open this page at localhost:8000 for camera access. Tap counting works either way.";
  }
}
function stopStream() {
  if (rafId) cancelAnimationFrame(rafId);
  rafId = null;
  if (stream) { stream.getTracks().forEach((t) => t.stop()); stream = null; }
}
function stopCamera() {
  stopStream();
  try { if (pose) pose.close(); } catch (e) {}
  pose = null;
  const v = $("cam");
  v.srcObject = null;
}
function onResults(res) {
  gotFrames = true;
  const cv = $("overlay"), ctx = cv.getContext("2d");
  if (cv.width !== res.image.width) { cv.width = res.image.width; cv.height = res.image.height; }
  ctx.clearRect(0, 0, cv.width, cv.height);
  const lm = res.poseLandmarks;
  if (!lm) return;
  if (window.drawConnectors && window.POSE_CONNECTIONS) {
    drawConnectors(ctx, lm, POSE_CONNECTIONS, { color: "rgba(79,140,255,0.85)", lineWidth: 3 });
    drawLandmarks(ctx, lm, { color: "#F4F6F8", lineWidth: 1, radius: 3 });
  }
  if (!S || !S.counter || S.resting) return;
  const [L, R] = KINDS[S.kind].joints;
  const vis = (tri) => tri.reduce((a, i) => a + (lm[i].visibility || 0), 0);
  const tri = vis(L) >= vis(R) ? L : R;
  const ang = angleDeg(lm[tri[0]], lm[tri[1]], lm[tri[2]]);
  if (S.counter.feed(ang) === "rep") registerRep();
}

loadPicker().catch(() => { $("wo-progress").textContent = "BRINA unreachable"; });
