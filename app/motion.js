/* MIT source credits and pinned versions in THIRD_PARTY.md. */
const Reel=(()=>{
// Pure helpers: easing, interpolation, colors. No DOM access (unit-tested in tests/).

const clamp = (v, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, v));
const lerp = (a, b, p) => a + (b - a) * p;

const smootherstep = (p) => p * p * p * (p * (p * 6 - 15) + 10);

const ease = {
  linear: (p) => p,
  smooth: smootherstep,
  inOut: (p) => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2),
  out: (p) => 1 - Math.pow(1 - p, 3),
  in: (p) => p * p * p,
  outBack: (p) => {
    const c1 = 1.70158;
    const c3 = c1 + 1;
    return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2);
  },
  thereAndBack: (p) => smootherstep(p < 0.5 ? 2 * p : 2 - 2 * p),
  // rush to the target then settle; nice for "pop" effects
  outElastic: (p) => (p === 0 || p === 1 ? p : Math.pow(2, -10 * p) * Math.sin((p * 10 - 0.75) * ((2 * Math.PI) / 3)) + 1),
};

function getEase(e) {
  if (typeof e === 'function') return e;
  if (e === undefined || e === null) return ease.smooth;
  const f = ease[e];
  if (!f) throw new Error(`unknown ease "${e}"`);
  return f;
}

// ---------- colors ----------
const NAMED = { white: [255, 255, 255, 1], black: [0, 0, 0, 1], transparent: [0, 0, 0, 0], none: [0, 0, 0, 0] };

function parseColor(s) {
  if (typeof s !== 'string') return null;
  const t = s.trim().toLowerCase();
  if (NAMED[t]) return NAMED[t].slice();
  let m = t.match(/^#([0-9a-f]{3,8})$/);
  if (m) {
    let h = m[1];
    if (h.length === 3 || h.length === 4) h = [...h].map((c) => c + c).join('');
    if (h.length !== 6 && h.length !== 8) return null;
    const n = (i) => parseInt(h.slice(i, i + 2), 16);
    return [n(0), n(2), n(4), h.length === 8 ? n(6) / 255 : 1];
  }
  m = t.match(/^rgba?\(([^)]+)\)$/);
  if (m) {
    const parts = m[1].split(/[ ,/]+/).filter(Boolean).map(Number);
    if (parts.length < 3 || parts.some(Number.isNaN)) return null;
    return [parts[0], parts[1], parts[2], parts.length > 3 ? parts[3] : 1];
  }
  return null;
}

function colorToString([r, g, b, a]) {
  const R = Math.round(r);
  const G = Math.round(g);
  const B = Math.round(b);
  return a >= 1 ? `rgb(${R},${G},${B})` : `rgba(${R},${G},${B},${+a.toFixed(3)})`;
}

function mixColor(a, b, p) {
  const ca = parseColor(a);
  const cb = parseColor(b);
  if (!ca || !cb) return p < 1 ? a : b;
  // fading from/to transparent keeps the other color's rgb
  if (ca[3] === 0) ca.splice(0, 3, cb[0], cb[1], cb[2]);
  if (cb[3] === 0) cb.splice(0, 3, ca[0], ca[1], ca[2]);
  return colorToString(ca.map((v, i) => lerp(v, cb[i], p)));
}

/** Tint a color toward white (amt in 0..1). */
function tint(color, amt) {
  return mixColor(color, '#ffffff', amt);
}

function withAlpha(color, alpha) {
  const c = parseColor(color);
  if (!c) return color;
  return colorToString([c[0], c[1], c[2], alpha]);
}

// ---------- generic interpolation ----------
const NUM_RE = /-?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?/gi;

function interpolateNumericString(a, b, p) {
  const na = a.match(NUM_RE);
  const nb = b.match(NUM_RE);
  if (!na || !nb || na.length !== nb.length) return null;
  const sa = a.split(NUM_RE);
  const sb = b.split(NUM_RE);
  if (sa.length !== sb.length || sa.some((s, i) => s !== sb[i])) return null;
  let out = sa[0];
  for (let i = 0; i < na.length; i++) {
    out += +lerp(parseFloat(na[i]), parseFloat(nb[i]), p).toFixed(3) + sa[i + 1];
  }
  return out;
}

function interpolate(a, b, p) {
  if (p <= 0) return a;
  if (p >= 1) return b;
  if (a === b) return b;
  if (typeof a === 'number' && typeof b === 'number') return lerp(a, b, p);
  if (Array.isArray(a) && Array.isArray(b)) {
    return b.map((bv, i) => (i < a.length ? interpolate(a[i], bv, p) : bv));
  }
  if (typeof a === 'string' && typeof b === 'string') {
    if (parseColor(a) && parseColor(b)) return mixColor(a, b, p);
    const s = interpolateNumericString(a, b, p);
    if (s !== null) return s;
  }
  // non-interpolable (text, booleans, mismatched paths): switch at the end
  return a;
}

// ---------- geometry ----------
const dist = (x1, y1, x2, y2) => Math.hypot(x2 - x1, y2 - y1);

/** Catmull-Rom spline through points -> cubic bezier path string. */
function smoothPath(points, tension = 0.5) {
  if (points.length < 2) return '';
  const p = points;
  let d = `M${p[0][0]} ${p[0][1]}`;
  for (let i = 0; i < p.length - 1; i++) {
    const p0 = p[i - 1] || p[i];
    const p1 = p[i];
    const p2 = p[i + 1];
    const p3 = p[i + 2] || p2;
    const t = tension / 3;
    const c1 = [p1[0] + (p2[0] - p0[0]) * t, p1[1] + (p2[1] - p0[1]) * t];
    const c2 = [p2[0] - (p3[0] - p1[0]) * t, p2[1] - (p3[1] - p1[1]) * t];
    d += ` C${r2(c1[0])} ${r2(c1[1])} ${r2(c2[0])} ${r2(c2[1])} ${r2(p2[0])} ${r2(p2[1])}`;
  }
  return d;
}

function polyPath(points, closed = false) {
  if (!points.length) return '';
  const d = points.map((q, i) => `${i ? 'L' : 'M'}${r2(q[0])} ${r2(q[1])}`).join(' ');
  return closed ? `${d} Z` : d;
}

const r2 = (v) => Math.round(v * 100) / 100;

function fmtTime(sec) {
  const s = Math.max(0, sec);
  const m = Math.floor(s / 60);
  const r = s - m * 60;
  return `${String(m).padStart(2, '0')}:${r.toFixed(1).padStart(4, '0')}`;
}

function fmtSrtTime(sec) {
  const ms = Math.round(Math.max(0, sec) * 1000);
  const h = Math.floor(ms / 3600000);
  const m = Math.floor((ms % 3600000) / 60000);
  const s = Math.floor((ms % 60000) / 1000);
  const f = ms % 1000;
  const p = (n, w = 2) => String(n).padStart(w, '0');
  return `${p(h)}:${p(m)}:${p(s)},${p(f, 3)}`;
}

/** Deterministic PRNG (mulberry32) so "random" visuals render identically every frame. */
function rng(seed = 1) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function softmax(xs, temp = 1) {
  const m = Math.max(...xs.map((x) => x / temp));
  const e = xs.map((x) => Math.exp(x / temp - m));
  const s = e.reduce((a, b) => a + b, 0);
  return e.map((v) => v / s);
}

return {ease,clamp,lerp,rng,fmtSrtTime,smoothPath};})();
// GVE js/animation.ts, TypeScript annotations removed
function spring({ t, from = 0, to = 1, config = {}, delay = 0 }) {
  const { damping = 10, mass = 1, stiffness = 100, overshootClamping = false } = config;
  const time = t - delay;
  if (time <= 0) return from;
  const w0 = Math.sqrt(stiffness / mass);
  const zeta = damping / (2 * Math.sqrt(stiffness * mass));
  // Progress of a 0 → 1 spring from rest. Like Remotion, any damping ratio ≥ 1 moves as critically
  // damped, so `damping: 200` is a quick, bounce-free ease rather than a physically overdamped crawl.
  let progress;
  if (zeta < 1) {
    const wd = w0 * Math.sqrt(1 - zeta * zeta);
    progress = 1 - Math.exp(-zeta * w0 * time) * (Math.cos(wd * time) + ((zeta * w0) / wd) * Math.sin(wd * time));
  } else {
    progress = 1 - Math.exp(-w0 * time) * (1 + w0 * time);
  }
  // As in Remotion, clamping caps progress at 1 at each instant, so it can still dip on the return swing.
  if (overshootClamping) progress = Math.min(progress, 1);
  return from + (to - from) * progress;
}


// BLEN cue.js, with explicit scene timings
function cue(S,expr) {
    var m = /^(\d+)(?:\.(\d+)|(e))?([+-][\d.]+)?$/.exec(String(expr));
    if (!m) throw new Error('bad cue ' + expr);
    var sc = S[+m[1] - 1], t;
    if (!sc) return 0;
    if (m[2] !== undefined) t = sc.cues[+m[2]];
    else if (m[3]) t = sc.start + sc.dur;
    else t = sc.start;
    return t + (m[4] ? parseFloat(m[4]) : 0);
  }
// Arm geometry adapted from StickKit.tsx
const poses={"point":[[[200,430],[140,540]],[[200,430],[290,450],[330,400]]],"raise":[[[200,430],[140,540]],[[200,430],[290,450],[300,340]]],"shrug":[[[200,430],[110,450],[90,380]],[[200,430],[290,450],[310,380]]],"hips":[[[200,430],[120,480],[190,540]],[[200,430],[280,480],[210,540]]],"think":[[[200,430],[140,540]],[[200,430],[290,440],[250,340]]],"cheer":[[[200,430],[100,380],[80,300]],[[200,430],[300,380],[320,300]]],"phone":[[[200,430],[140,540]],[[200,430],[290,450],[300,360]]]};
