/**
 * erDuo-MotionCraft Core — Easing curves, springs, stepped time, and beat helpers.
 * Copyright (c) 2026 耳朵Kerber — MIT License.
 * Adapted in concept from huashu-art-motion lib/motion.js (MIT License). See THIRD_PARTY_NOTICES.md and LICENSES/.
 */

import { clamp } from './math.js';

export const seg = (t, a, b) => (b === a ? (t >= b ? 1 : 0) : clamp((t - a) / (b - a)));
export const at = (t, t0, dur) => (dur <= 0 ? (t >= t0 ? 1 : 0) : clamp((t - t0) / dur));

/** Quantize continuous time into stop-motion fps steps (e.g. 12fps on twos). */
export const step = (t, fps = 12) => Math.floor(t * fps + 1e-6) / fps;

/** Analytic easing curves */
export const linear = (p) => clamp(p);
export const smooth = (p) => {
  const t = clamp(p);
  return t * t * t * (10 - 15 * t + 6 * t * t);
};
export const thereAndBack = (p) => {
  const t = clamp(p);
  return smooth(t < 0.5 ? 2 * t : 2 * (1 - t));
};
export const wiggle = (p, count = 2) => thereAndBack(p) * Math.sin(count * Math.PI * clamp(p));
export const sineInOut = (p) => -(Math.cos(Math.PI * clamp(p)) - 1) / 2;
export const quadIn = (p) => { const t = clamp(p); return t * t; };
export const quadOut = (p) => { const t = clamp(p); return 1 - (1 - t) * (1 - t); };
export const cubicIn = (p) => { const t = clamp(p); return t * t * t; };
export const cubicOut = (p) => { const t = clamp(p); return 1 - Math.pow(1 - t, 3); };
export const cubicInOut = (p) => {
  const t = clamp(p);
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
};
export const quartOut = (p) => { const t = clamp(p); return 1 - Math.pow(1 - t, 4); };
export const quintOut = (p) => { const t = clamp(p); return 1 - Math.pow(1 - t, 5); };
export const expoIn = (p) => {
  const t = clamp(p);
  return t <= 0 ? 0 : Math.pow(2, 10 * t - 10);
};
export const expoOut = (p) => {
  const t = clamp(p);
  return t >= 1 ? 1 : 1 - Math.pow(2, -10 * t);
};
export const expoInOut = (p) => {
  const t = clamp(p);
  if (t <= 0) return 0;
  if (t >= 1) return 1;
  return t < 0.5 ? Math.pow(2, 20 * t - 10) / 2 : (2 - Math.pow(2, -20 * t + 10)) / 2;
};
export const backOut = (p, s = 1.70158) => {
  const t = clamp(p) - 1;
  return 1 + (s + 1) * t * t * t + s * t * t;
};
export const elasticOut = (p) => {
  const t = clamp(p);
  if (t <= 0) return 0;
  if (t >= 1) return 1;
  return Math.pow(2, -10 * t) * Math.sin((t * 10 - 0.75) * ((2 * Math.PI) / 3)) + 1;
};

/** CSS cubic-bezier solver using Newton-Raphson. */
export function bezier(x1, y1, x2, y2) {
  const cx = 3 * x1;
  const bx = 3 * (x2 - x1) - cx;
  const ax = 1 - cx - bx;
  const cy = 3 * y1;
  const by = 3 * (y2 - y1) - cy;
  const ay = 1 - cy - by;
  const X = (s) => ((ax * s + bx) * s + cx) * s;
  const Y = (s) => ((ay * s + by) * s + cy) * s;
  const dX = (s) => (3 * ax * s + 2 * bx) * s + cx;
  return (p) => {
    const t = clamp(p);
    if (t <= 0) return 0;
    if (t >= 1) return 1;
    let s = t;
    for (let k = 0; k < 8; k++) {
      const err = X(s) - t;
      const d = dX(s);
      if (Math.abs(err) < 1e-6 || Math.abs(d) < 1e-6) break;
      s -= err / d;
    }
    return Y(clamp(s));
  };
}

export const appleOut = bezier(0.25, 0.1, 0.25, 1);
export const emphasized = bezier(0.2, 0, 0, 1);
export const longTail = bezier(0.33, 0, 0.2, 1);
export const snappyCurve = bezier(0.75, 0, 0.25, 1);

/** SwiftUI-style physical spring displacement (0 -> 1 with optional bounce). */
export function spring(t, { duration = 0.5, bounce = 0, v0 = 0 } = {}) {
  if (t <= 0) return 0;
  const w = (2 * Math.PI) / Math.max(0.05, duration);
  const z = 1 - bounce;
  let x;
  if (Math.abs(z - 1) < 1e-4) {
    x = Math.exp(-w * t) * (1 + (w - v0) * t);
  } else if (z < 1) {
    const wd = w * Math.sqrt(1 - z * z);
    x = Math.exp(-z * w * t) * (Math.cos(wd * t) + ((z * w - v0) / wd) * Math.sin(wd * t));
  } else {
    const r = Math.sqrt(z * z - 1);
    const a = -w * (z - r);
    const b = -w * (z + r);
    const A = (-v0 - b) / (a - b);
    x = A * Math.exp(a * t) + (1 - A) * Math.exp(b * t);
  }
  return 1 - x;
}

/** Underdamped frequency/decay spring step response for kinetic typography. */
export const springHz = (t, freq = 2.5, decay = 9) =>
  t <= 0 ? 0 : 1 - Math.exp(-decay * t) * Math.cos(2 * Math.PI * freq * t);

/** Inertial settle oscillation. */
export const settle = (t, amp = 1, freq = 3, decay = 5) =>
  t <= 0 ? 0 : (amp * Math.sin(2 * Math.PI * freq * t)) / Math.exp(decay * t);

/** Staggered progress for item i of n. */
export const lagged = (i, n, p, lagRatio = 0.08) =>
  clamp(clamp(p) * (1 + Math.max(0, n - 1) * lagRatio) - i * lagRatio);

/** Impact slam scale curve: from -> under (0.94) -> 1.0. */
export const slamK = (k, from = 1.65, under = 0.92) => {
  if (k <= 0) return from;
  if (k < 0.58) return from - (from - under) * (k / 0.58);
  if (k < 1) return under + (1 - under) * ((k - 0.58) / 0.42);
  return 1;
};

export const slam = (t, start = 0, { dur = 0.22, from = 1.65, under = 0.92 } = {}) =>
  t < start ? 0 : slamK((t - start) / dur, from, under);

export const beat = (n, bpm = 120) => (n * 60) / bpm;

export const onBeat = (barTime, revealP, trDur) => barTime - revealP * trDur;

export const PULSE = {
  punch: 0.28,
  pan: 0.3,
  slam: 0.17,
  k: 0.25,
  push: 0.9,
  glide: 0.7,
  pull: 1.1,
};

export const EASING_PRESETS = {
  linear,
  smooth,
  sineInOut,
  cubicIn,
  cubicOut,
  cubicInOut,
  quartOut,
  quintOut,
  expoIn,
  expoOut,
  expoInOut,
  backOut,
  elasticOut,
  appleOut,
  emphasized,
  longTail,
  snappyCurve,
};
