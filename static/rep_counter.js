/* Rep counting core (Dec 1, 2026) -- pure logic, no DOM:
   the camera page feeds it joint angles, node tests feed it
   synthetic ones. A rep = go below the "down" threshold,
   then come back above the "up" threshold (hysteresis, so
   jitter at the bottom never double-counts). */
(function (global) {
  function angleDeg(a, b, c) {
    const v1 = { x: a.x - b.x, y: a.y - b.y };
    const v2 = { x: c.x - b.x, y: c.y - b.y };
    const dot = v1.x * v2.x + v1.y * v2.y;
    const m1 = Math.hypot(v1.x, v1.y), m2 = Math.hypot(v2.x, v2.y);
    if (!m1 || !m2) return null;
    let cos = dot / (m1 * m2);
    cos = Math.max(-1, Math.min(1, cos));
    return Math.acos(cos) * 180 / Math.PI;
  }

  function createCounter(downBelow, upAbove) {
    let state = "up", count = 0;
    return {
      feed(angle) {
        if (angle == null || isNaN(angle)) return null;
        if (state === "up" && angle < downBelow) { state = "down"; return "down"; }
        if (state === "down" && angle > upAbove) { state = "up"; count++; return "rep"; }
        return null;
      },
      get count() { return count; },
      reset() { state = "up"; count = 0; },
    };
  }

  const api = { angleDeg, createCounter };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  global.RepCounterLib = api;
})(typeof window !== "undefined" ? window : globalThis);
