/**
 * MotionCraft Core — Canvas utilities: offscreen scratch pool, deterministic grain/paper tiles,
 * CJK-aware text wrap/fit, rounded boxes, and geometric helpers.
 */

import { clamp, hex, rng, noise2 } from './math.js';
import { fontSpec } from './stage.js';

const _scratchPool = new Map();
const _cachedTiles = new Map();

export function makeCanvas(w, h) {
  const cv = document.createElement('canvas');
  cv.width = Math.max(1, Math.round(w));
  cv.height = Math.max(1, Math.round(h));
  return cv;
}

export function scratch(key, w, h, options = {}) {
  const tw = Math.max(1, Math.round(w));
  const th = Math.max(1, Math.round(h));
  const wrf = Boolean(options?.willReadFrequently);
  const poolKey = wrf ? `${key}__wrf` : key;
  let cv = _scratchPool.get(poolKey);
  if (!cv) {
    cv = makeCanvas(tw, th);
    _scratchPool.set(poolKey, cv);
  } else if (cv.width !== tw || cv.height !== th) {
    cv.width = tw;
    cv.height = th;
  }
  const g = cv.getContext('2d', wrf ? { willReadFrequently: true } : undefined);
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalAlpha = 1;
  g.globalCompositeOperation = 'source-over';
  g.filter = 'none';
  g.shadowBlur = 0;
  g.shadowColor = 'transparent';
  g.clearRect(0, 0, tw, th);
  return cv;
}

export function cachedTile(key, w, h, drawFn) {
  const fullKey = `${key}_${w}x${h}`;
  let cv = _cachedTiles.get(fullKey);
  if (!cv) {
    cv = makeCanvas(w, h);
    drawFn(cv.getContext('2d'), w, h);
    _cachedTiles.set(fullKey, cv);
  }
  return cv;
}

/** Deterministic monochrome film grain tile (256x256). */
export function grainTile(variant = 0, seed = 20261227) {
  return cachedTile(`grain_${variant}_${seed}`, 256, 256, (g, w, h) => {
    const r = rng(seed + variant * 7919);
    const im = g.createImageData(w, h);
    const d = im.data;
    for (let i = 0; i < w * h; i++) {
      const v = clamp(Math.round(128 + (r() + r() + r() - 1.5) * 96), 0, 255);
      const o = i * 4;
      d[o] = v;
      d[o + 1] = v;
      d[o + 2] = v;
      d[o + 3] = 255;
    }
    g.putImageData(im, 0, 0);
  });
}

/** Deterministic tactile paper texture tile for collage/editorial templates. */
export function paperTile(baseHex = '#efe7d6', seed = 31) {
  return cachedTile(`paper_${baseHex}_${seed}`, 256, 256, (g, w, h) => {
    const [br, bg, bb] = hex(baseHex);
    const r = rng(seed);
    const im = g.createImageData(w, h);
    const d = im.data;
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        const n = (noise2(x / 18, y / 18, seed) - 0.5) * 16 + (r() - 0.5) * 12;
        const o = (y * w + x) * 4;
        d[o] = clamp(br + n, 0, 255);
        d[o + 1] = clamp(bg + n, 0, 255);
        d[o + 2] = clamp(bb + n, 0, 255);
        d[o + 3] = 255;
      }
    }
    g.putImageData(im, 0, 0);
    // Subtle paper fibers
    g.lineWidth = 1;
    for (let i = 0; i < 120; i++) {
      const x0 = r() * w;
      const y0 = r() * h;
      const ang = r() * Math.PI * 2;
      const len = 5 + r() * 14;
      g.strokeStyle = `rgba(${Math.max(0, br - 60)},${Math.max(0, bg - 65)},${Math.max(0, bb - 70)},${(0.05 + r() * 0.08).toFixed(3)})`;
      g.beginPath();
      g.moveTo(x0, y0);
      g.lineTo(x0 + Math.cos(ang) * len, y0 + Math.sin(ang) * len);
      g.stroke();
    }
  });
}

/** Draw a rounded rectangle path. */
export function roundRectPath(c, x, y, w, h, r = 0) {
  const rad = Math.max(0, Math.min(r, w / 2, h / 2));
  c.beginPath();
  c.moveTo(x + rad, y);
  c.arcTo(x + w, y, x + w, y + h, rad);
  c.arcTo(x + w, y + h, x, y + h, rad);
  c.arcTo(x, y + h, x, y, rad);
  c.arcTo(x, y, x + w, y, rad);
  c.closePath();
}

/** CJK-aware text wrapping. */
export function wrapText(c, text, maxW, font) {
  c.save();
  if (font) c.font = font;
  const tokens = String(text ?? '').match(/[A-Za-z0-9.,%+\-'’]+\s*|\s+|./gu) || [];
  const lines = [];
  let cur = '';
  for (const tk of tokens) {
    if (tk === '\n') {
      lines.push(cur.trimEnd());
      cur = '';
      continue;
    }
    const candidate = cur + tk.trimEnd();
    if (cur && c.measureText(candidate).width > maxW && !/^[，。、：；！？」』）》,.!?)]$/.test(tk)) {
      lines.push(cur.trimEnd());
      cur = tk.trimStart();
    } else {
      cur += tk;
    }
  }
  if (cur.trim()) lines.push(cur.trimEnd());
  c.restore();
  return lines.length ? lines : [''];
}

/** Fit text size down until it fits within maxW and maxLines. */
export function fitText(c, text, maxW, startSize, familyKey = 'sans', { weight = '800', maxLines = 1, minRatio = 0.42 } = {}) {
  let size = startSize;
  const minSize = Math.max(14, startSize * minRatio);
  let lines = [String(text ?? '')];
  while (size >= minSize) {
    const f = fontSpec(familyKey, size, weight);
    lines = wrapText(c, text, maxW, f);
    c.save();
    c.font = f;
    const fits = lines.length <= maxLines && lines.every((l) => c.measureText(l).width <= maxW + 1);
    c.restore();
    if (fits) return { size, lines, font: f };
    size *= 0.94;
  }
  const f = fontSpec(familyKey, minSize, weight);
  lines = wrapText(c, text, maxW, f).slice(0, maxLines);
  return { size: minSize, lines, font: f };
}

/** Measure text width safely with optional letter spacing. */
export function measureTracked(c, text, font, track = 0) {
  c.save();
  c.font = font;
  const chars = Array.from(String(text ?? ''));
  if (!chars.length) {
    c.restore();
    return 0;
  }
  const total = chars.reduce((sum, ch) => sum + c.measureText(ch).width, 0) + Math.max(0, chars.length - 1) * track;
  c.restore();
  return total;
}

/** Draw tracked text (works reliably in browsers even without CSS letterSpacing support). */
export function drawTrackedText(c, text, x, y, {
  font,
  fill,
  stroke,
  strokeW = 0,
  track = 0,
  align = 'center',
  baseline = 'middle',
} = {}) {
  const chars = Array.from(String(text ?? ''));
  if (!chars.length) return 0;
  c.save();
  if (font) c.font = font;
  c.textBaseline = baseline;
  c.textAlign = 'left';
  const widths = chars.map((ch) => c.measureText(ch).width);
  const total = widths.reduce((a, b) => a + b, 0) + Math.max(0, chars.length - 1) * track;
  let cx = align === 'center' ? x - total / 2 : align === 'right' ? x - total : x;
  if (stroke && strokeW > 0) {
    c.lineJoin = 'round';
    c.lineCap = 'round';
    c.strokeStyle = stroke;
    c.lineWidth = strokeW;
    let sx = cx;
    chars.forEach((ch, i) => {
      c.strokeText(ch, sx, y);
      sx += widths[i] + track;
    });
  }
  if (fill) {
    c.fillStyle = fill;
    chars.forEach((ch, i) => {
      c.fillText(ch, cx, y);
      cx += widths[i] + track;
    });
  }
  c.restore();
  return total;
}

/** Draw tabular-width digits so counters never jitter horizontally. */
export function drawTabularText(c, str, x, y, { align = 'center', digitW = null } = {}) {
  const chars = Array.from(String(str));
  const dw = digitW ?? c.measureText('0').width;
  const widths = chars.map((ch) => (/[0-9]/.test(ch) ? dw : c.measureText(ch).width));
  const total = widths.reduce((a, b) => a + b, 0);
  let cx = align === 'right' ? x - total : align === 'center' ? x - total / 2 : x;
  const prevAlign = c.textAlign;
  c.textAlign = 'center';
  chars.forEach((ch, i) => {
    c.fillText(ch, cx + widths[i] / 2, y);
    cx += widths[i];
  });
  c.textAlign = prevAlign;
  return total;
}

/** Radial glow helper (additive by default). */
export function drawGlow(c, x, y, r, color = '#ffffff', alpha = 1, additive = true) {
  if (r <= 0 || alpha <= 0) return;
  const [cr, cg, cb] = hex(color);
  c.save();
  if (additive) c.globalCompositeOperation = 'lighter';
  const g = c.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, `rgba(${cr},${cg},${cb},${clamp(alpha)})`);
  g.addColorStop(0.28, `rgba(${cr},${cg},${cb},${clamp(alpha * 0.52)})`);
  g.addColorStop(0.62, `rgba(${cr},${cg},${cb},${clamp(alpha * 0.14)})`);
  g.addColorStop(1, `rgba(${cr},${cg},${cb},0)`);
  c.fillStyle = g;
  c.fillRect(x - r, y - r, r * 2, r * 2);
  c.restore();
}

/** Vignette overlay. */
export function drawVignette(c, w, h, strength = 0.45, tint = '0,0,0') {
  if (strength <= 0) return;
  const R = Math.hypot(w, h) * 0.55;
  const g = c.createRadialGradient(w / 2, h / 2, R * 0.42, w / 2, h / 2, R);
  g.addColorStop(0, `rgba(${tint},0)`);
  g.addColorStop(1, `rgba(${tint},${clamp(strength, 0, 0.9)})`);
  c.save();
  c.fillStyle = g;
  c.fillRect(0, 0, w, h);
  c.restore();
}

/** Draw source canvas/image with cover-fit inside target rect. */
export function drawCover(c, src, x = 0, y = 0, w = c.canvas.width, h = c.canvas.height) {
  if (!src) return;
  const sw = src.width || src.naturalWidth || w;
  const sh = src.height || src.naturalHeight || h;
  const scale = Math.max(w / sw, h / sh);
  const dw = sw * scale;
  const dh = sh * scale;
  c.drawImage(src, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh);
}

/** Normalized 4x4 Bayer ordered dithering threshold matrix [0..15] / 16. */
export const BAYER_4 = [
  0, 8, 2, 10,
  12, 4, 14, 6,
  3, 11, 1, 9,
  15, 7, 13, 5,
].map((v) => (v + 0.5) / 16);

/** Normalized 8x8 Bayer ordered dithering threshold matrix [0..63] / 64. */
export const BAYER_8 = [
  0, 32, 8, 40, 2, 34, 10, 42,
  48, 16, 56, 24, 50, 18, 58, 26,
  12, 44, 4, 36, 14, 46, 6, 38,
  60, 28, 52, 20, 62, 30, 54, 22,
  3, 35, 11, 43, 1, 33, 9, 41,
  51, 19, 59, 27, 49, 17, 57, 25,
  15, 47, 7, 39, 13, 45, 5, 37,
  63, 31, 55, 23, 61, 29, 53, 21,
].map((v) => (v + 0.5) / 64);

/**
 * Sample source canvas/image luminance on a cols x rows grid.
 * Returns Float32Array of length cols*rows with values in [0, 1].
 */
export function lumaGrid(src, cols, rows) {
  const cw = Math.max(1, Math.round(cols));
  const ch = Math.max(1, Math.round(rows));
  const out = new Float32Array(cw * ch);
  if (!src) {
    out.fill(0.5);
    return out;
  }
  const cv = scratch('luma_grid_tmp', cw, ch, { willReadFrequently: true });
  const g = cv.getContext('2d', { willReadFrequently: true });
  g.drawImage(src, 0, 0, cw, ch);
  const data = g.getImageData(0, 0, cw, ch).data;
  for (let i = 0; i < cw * ch; i++) {
    const o = i * 4;
    out[i] = (0.299 * data[o] + 0.587 * data[o + 1] + 0.114 * data[o + 2]) / 255;
  }
  return out;
}

/**
 * Draw a refined, deterministic bottom-right studio attribution watermark pill.
 * Scales responsively across 16:9 / 9:16 / 1:1 and stays legible on solid or transparent outputs.
 */
export function drawWatermark(c, width, height, text = '© 耳朵Kerber · erDuo-MotionCraft') {
  const label = String(text || '© 耳朵Kerber · erDuo-MotionCraft').trim();
  if (!label) return;
  const u = Math.min(width, height) / 1080;
  const padX = 28 * u;
  const padY = 24 * u;
  const fontSize = Math.max(12, Math.round(18 * u));
  const pillH = Math.max(24, Math.round(34 * u));
  const innerPadL = Math.max(10, Math.round(12 * u));
  const innerPadR = Math.max(10, Math.round(14 * u));
  const dotR = Math.max(2.5, 3.6 * u);
  const dotGap = Math.max(6, 8 * u);

  c.save();
  c.font = fontSpec('sans', fontSize, '600');
  const tw = c.measureText(label).width;
  const pillW = innerPadL + dotR * 2 + dotGap + tw + innerPadR;
  const px = width - padX - pillW;
  const py = height - padY - pillH;
  const rad = pillH / 2;

  roundRectPath(c, px, py, pillW, pillH, rad);
  c.fillStyle = 'rgba(11, 13, 16, 0.56)';
  c.fill();
  c.strokeStyle = 'rgba(229, 169, 60, 0.42)';
  c.lineWidth = Math.max(1, 1.2 * u);
  c.stroke();

  c.fillStyle = '#e5a93c';
  c.beginPath();
  c.arc(px + innerPadL + dotR, py + pillH / 2, dotR, 0, Math.PI * 2);
  c.fill();

  c.fillStyle = 'rgba(242, 239, 231, 0.88)';
  c.textAlign = 'left';
  c.textBaseline = 'middle';
  c.fillText(label, px + innerPadL + dotR * 2 + dotGap, py + pillH / 2 + Math.max(0.5, 0.8 * u));
  c.restore();
}
