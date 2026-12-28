/**
 * MotionCraft Core — Deterministic math, seeded PRNG, and color helpers.
 * Zero dependencies; safe in both Browser and Node.js.
 */

export const TAU = Math.PI * 2;

export const clamp = (v, min = 0, max = 1) => Math.min(max, Math.max(min, v));

export const lerp = (a, b, t) => a + (b - a) * t;

export const invLerp = (a, b, v) => (b === a ? 0 : (v - a) / (b - a));

export const seg = (t, a, b) => (b === a ? (t >= b ? 1 : 0) : clamp((t - a) / (b - a)));

export const smooth = (x) => {
  const t = clamp(x);
  return t * t * (3 - 2 * t);
};

export const ss = (t, a, b) => smooth(seg(t, a, b));

/**
 * Deterministic 2D hash returning [0, 1).
 */
export function hash(n, seed = 0) {
  const x = Math.sin(n * 127.1 + seed * 311.7 + 74.7) * 43758.5453123;
  return x - Math.floor(x);
}

/**
 * Mulberry32 deterministic PRNG returning () => [0, 1).
 */
export function rng(seed = 1) {
  let a = (seed >>> 0) || 1;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * 1D smooth value noise returning [-1, 1].
 */
export function noise1(x, seed = 0) {
  const i = Math.floor(x);
  const f = x - i;
  return lerp(hash(i, seed), hash(i + 1, seed), smooth(f)) * 2 - 1;
}

/**
 * 2D smooth value noise returning [0, 1].
 */
export function noise2(x, y, seed = 0) {
  const xi = Math.floor(x);
  const yi = Math.floor(y);
  const xf = x - xi;
  const yf = y - yi;
  const u = smooth(xf);
  const v = smooth(yf);
  const n00 = hash(xi * 57 + yi * 131, seed);
  const n10 = hash((xi + 1) * 57 + yi * 131, seed);
  const n01 = hash(xi * 57 + (yi + 1) * 131, seed);
  const n11 = hash((xi + 1) * 57 + (yi + 1) * 131, seed);
  return lerp(lerp(n00, n10, u), lerp(n01, n11, u), v);
}

/**
 * Fade in / hold / fade out envelope.
 */
export function fadeEnvelope(t, start, end, fin = 0.25, fout = 0.25) {
  if (t <= start || t >= end) return 0;
  const a = fin > 0 ? ss(t, start, start + fin) : 1;
  const b = fout > 0 ? 1 - ss(t, end - fout, end) : 1;
  return Math.min(a, b);
}

/**
 * Parse hex color (#rgb or #rrggbb) into [r, g, b].
 */
export function hex(color) {
  if (Array.isArray(color)) return [color[0] | 0, color[1] | 0, color[2] | 0];
  let h = String(color || '#000000').trim().replace(/^#/, '');
  if (h.length === 3) h = h.split('').map((c) => c + c).join('');
  if (h.length !== 6 || !/^[0-9a-fA-F]{6}$/.test(h)) return [255, 255, 255];
  return [
    parseInt(h.slice(0, 2), 16),
    parseInt(h.slice(2, 4), 16),
    parseInt(h.slice(4, 6), 16),
  ];
}

export function rgba(color, alpha = 1) {
  if (typeof color === 'string' && color.startsWith('rgba(')) return color;
  const [r, g, b] = hex(color);
  return `rgba(${r},${g},${b},${clamp(alpha, 0, 1).toFixed(4)})`;
}

export function mix(c1, c2, t) {
  const a = hex(c1);
  const b = hex(c2);
  const k = clamp(t);
  return (
    '#' +
    [0, 1, 2]
      .map((i) => Math.round(lerp(a[i], b[i], k)).toString(16).padStart(2, '0'))
      .join('')
  );
}

export function formatNumber(v, decimals = 0, separator = true) {
  const num = Number(v);
  if (!Number.isFinite(num)) return '0';
  const abs = Math.abs(num).toFixed(decimals);
  const [intPart, fracPart] = abs.split('.');
  const formattedInt = separator ? intPart.replace(/\B(?=(\d{3})+(?!\d))/g, ',') : intPart;
  return (num < 0 ? '−' : '') + formattedInt + (fracPart ? `.${fracPart}` : '');
}
