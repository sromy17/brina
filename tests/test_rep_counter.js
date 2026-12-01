const { angleDeg, createCounter } = require("../static/rep_counter.js");

// geometry: right angle and straight line
const r = angleDeg({x:1,y:0},{x:0,y:0},{x:0,y:1});
if (Math.abs(r - 90) > 0.01) throw new Error("right angle " + r);
const s = angleDeg({x:-1,y:0},{x:0,y:0},{x:1,y:0});
if (Math.abs(s - 180) > 0.01) throw new Error("straight " + s);

// a clean push-up stream: up 170 -> down 80 -> up 170, x3
const c = createCounter(100, 155);
const stream = [170,150,120,95,80,110,150,168, 170,140,100,85,120,160, 165,130,95,90,140,170];
let reps = 0;
for (const a of stream) if (c.feed(a) === "rep") reps++;
if (reps !== 3 || c.count !== 3) throw new Error("reps " + reps);

// jitter at the bottom must not double-count
const c2 = createCounter(100, 155);
[170, 95, 105, 92, 108, 96, 150, 168].forEach(a => c2.feed(a));
if (c2.count !== 1) throw new Error("jitter count " + c2.count);

// never reaching the top = no rep
const c3 = createCounter(100, 155);
[170, 90, 120, 90, 130].forEach(a => c3.feed(a));
if (c3.count !== 0) throw new Error("partial count " + c3.count);

console.log("REP COUNTER PASS: geometry + hysteresis + jitter");
