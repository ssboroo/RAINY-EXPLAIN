/**
 * erDuo-MotionCraft (MotionCraft Templates) — Print, Analog & Hand-Crafted Textures (8 executable templates, prefix: tex.*).
 * Copyright (c) 2026 耳朵Kerber — MIT License.
 * Contains independently re-implemented Canvas2D templates referencing ideas from
 * anidoodle (Apache-2.0, modified/rewritten), mg-styles-15 (MIT), and lemo-opuscar (MIT code ideas only).
 * See THIRD_PARTY_NOTICES.md and LICENSES/.
 * All texture templates support both sceneA processing (transparent: false) and pure alpha overlay export (transparent: true).
 * Pixel/tone effects sample on compact luma grids so previews stay smooth.
 */

import { clamp, lerp, rgba, hex, rng, hash } from '../core/math.js';
import {
  grainTile, paperTile, drawVignette, scratch, lumaGrid, BAYER_4, BAYER_8,
} from '../core/canvas.js';

export const TEXTURE_TEMPLATES = [
  // 1. 宣纸纤维噪点质感
  {
    id: 'tex.paper-grain',
    track: 'code',
    category: 'texture',
    name: '手工纸纹颗粒叠层',
    nameEn: 'Tactile Paper Fiber Grain',
    description: '平铺手工纸纤维肌理 + 柔和暗角 + 微弱纸张暖调，让数码画面瞬间拥有印刷温度',
    tags: ['质感', '纸纹', '颗粒', '手绘', '复古', '透明叠层'],
    source: { type: 'inspired', origin: 'anidoodle (Apache-2.0 概念启发 · 独立重写) / mg-styles-15 (MIT)', ref: 'scrapbookKit.ts / demos/06-collage' },
    defaultDuration: 3.5,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'paperColor', label: '纸张色调', type: 'color', default: '#efe5d1' },
      { key: 'opacity', label: '纹理浓度', type: 'number', default: 0.42, min: 0.1, max: 0.85, step: 0.04 },
      { key: 'vignette', label: '边缘暗角', type: 'number', default: 0.34, min: 0, max: 0.75, step: 0.04 },
    ],
    render({ ctx: c, width: W, height: H, sceneA, transparent, params }) {
      if (!transparent && sceneA) c.drawImage(sceneA, 0, 0, W, H);
      const pTile = paperTile(params.paperColor, 57);
      const gTile = grainTile(0, 991);

      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'multiply';
      c.globalAlpha = transparent ? params.opacity * 0.55 : params.opacity;
      c.fillStyle = c.createPattern(pTile, 'repeat');
      c.fillRect(0, 0, W, H);
      c.restore();

      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'overlay';
      c.globalAlpha = params.opacity * 0.45;
      c.fillStyle = c.createPattern(gTile, 'repeat');
      c.fillRect(0, 0, W, H);
      c.restore();

      if (params.vignette > 0) drawVignette(c, W, H, params.vignette, '24,18,12');
    },
  },

  // 2. Risograph 双色套印错位
  {
    id: 'tex.risograph',
    track: 'code',
    category: 'texture',
    name: 'Risograph 双色套印错位',
    nameEn: 'Two-Ink Risograph Misregister',
    description: '将画面分色成朱红与群青双色油墨网版并刻意错位套印，附孔版印刷颗粒感',
    tags: ['质感', 'Risograph', '套印', '双色', '印刷', '透明叠层'],
    source: { type: 'inspired', origin: 'lemo-opuscar (MIT 代码概念启发 · 独立重写)', ref: 'styles/risograph/demo/film.js' },
    defaultDuration: 3.5,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'inkA', label: '油墨色 A', type: 'color', default: '#e6513c' },
      { key: 'inkB', label: '油墨色 B', type: 'color', default: '#1e5aa8' },
      { key: 'offset', label: '套印错位 px', type: 'number', default: 10, min: 2, max: 24, step: 2 },
      { key: 'paperColor', label: '纸底色', type: 'color', default: '#f4eee0' },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      const u = Math.min(W, H) / 1080;
      const off = params.offset * u;
      const cols = Math.max(84, Math.round(W / 12));
      const rows = Math.max(52, Math.round(H / 12));
      const lum = sceneA ? lumaGrid(sceneA, cols, rows) : null;
      const cw = W / cols;
      const ch = H / rows;
      const jitter = Math.sin(Math.floor(t * 8) * 1.7) * 2 * u;

      if (!transparent) {
        c.fillStyle = params.paperColor;
        c.fillRect(0, 0, W, H);
      }

      // Draw ink plate A (warm highlight/mid) and ink plate B (shadow)
      const drawPlate = (color, dx, dy, isDarkPlate) => {
        c.save();
        c.globalCompositeOperation = transparent ? 'source-over' : 'multiply';
        c.fillStyle = color;
        c.beginPath();
        for (let y = 0; y < rows; y++) {
          for (let x = 0; x < cols; x++) {
            const v = lum ? lum[y * cols + x] : 0.45 + 0.35 * Math.sin(x * 0.14 + y * 0.1);
            const ink = isDarkPlate ? clamp((0.46 - v) * 1.55) : clamp((v - 0.05) * 1.45);
            if (ink < 0.08) continue;
            const r = Math.max(cw, ch) * 0.56 * Math.sqrt(ink);
            const cx = x * cw + cw / 2 + dx;
            const cy = y * ch + ch / 2 + dy;
            c.moveTo(cx + r, cy);
            c.arc(cx, cy, r, 0, Math.PI * 2);
          }
        }
        c.fill();
        c.restore();
      };

      drawPlate(params.inkA, -off + jitter, -off * 0.4, false);
      drawPlate(params.inkB, off - jitter, off * 0.4, true);

      // Subtle print drum speckle
      const gt = grainTile(1, 512);
      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'overlay';
      c.globalAlpha = 0.22;
      c.fillStyle = c.createPattern(gt, 'repeat');
      c.fillRect(0, 0, W, H);
      c.restore();
    },
  },

  // 3. 经典报刊 AM 半调网点
  {
    id: 'tex.halftone',
    track: 'code',
    category: 'texture',
    name: '经典报刊半调网点',
    nameEn: 'Classic AM Halftone Screen',
    description: '按画面明暗采样 45° 斜网点阵面积，复古报纸、档案影印与波普艺术质感',
    tags: ['质感', '半调', '网点', '报纸', '波普', '透明叠层'],
    source: { type: 'inspired', origin: 'anidoodle (Apache-2.0 概念启发 · 独立重写)', ref: 'engine/src/canvas-core/halftone.ts' },
    defaultDuration: 3.5,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'dotColor', label: '网点墨色', type: 'color', default: '#1c1916' },
      { key: 'paperColor', label: '纸底颜色', type: 'color', default: '#ebe3d0' },
      { key: 'pitch', label: '网点间距', type: 'number', default: 16, min: 10, max: 30, step: 2 },
      { key: 'contrast', label: '反差倍率', type: 'number', default: 1.15, min: 0.6, max: 1.8, step: 0.05 },
    ],
    render({ ctx: c, width: W, height: H, sceneA, transparent, params }) {
      const u = Math.min(W, H) / 1080;
      const stepPx = Math.max(8, params.pitch * u);
      const cols = Math.ceil(W / stepPx);
      const rows = Math.ceil(H / stepPx);
      const lum = sceneA ? lumaGrid(sceneA, cols, rows) : null;

      if (!transparent) {
        c.fillStyle = params.paperColor;
        c.fillRect(0, 0, W, H);
      }

      c.save();
      c.fillStyle = params.dotColor;
      c.globalAlpha = transparent ? 0.56 : 0.94;
      c.beginPath();
      for (let ry = 0; ry < rows; ry++) {
        for (let rx = 0; rx < cols; rx++) {
          const cx = rx * stepPx + (ry % 2 === 0 ? stepPx * 0.25 : stepPx * 0.75);
          const cy = ry * stepPx + stepPx * 0.5;
          const v = lum
            ? lum[ry * cols + rx]
            : clamp(0.2 + 0.75 * Math.hypot((cx - W / 2) / (W * 0.62), (cy - H / 2) / (H * 0.62)));
          const dark = clamp((1 - v - 0.5) * params.contrast + 0.5);
          const r = stepPx * 0.54 * Math.sqrt(dark);
          if (r < 0.8) continue;
          c.moveTo(cx + r, cy);
          c.arc(cx, cy, r, 0, Math.PI * 2);
        }
      }
      c.fill();
      c.restore();
    },
  },

  // 4. 1-bit Bayer 有序抖动
  {
    id: 'tex.one-bit-dither',
    track: 'code',
    category: 'texture',
    name: '1-bit Bayer 有序抖动',
    nameEn: '1-Bit Ordered Bayer Dither',
    description: '8×8 Bayer 矩阵二值化抖动效果，复古早期 Mac 与电子墨水屏极客气质',
    tags: ['质感', '抖动', '1-bit', '像素', '复古', '透明叠层'],
    source: { type: 'inspired', origin: 'lemo-opuscar (MIT 代码概念启发 · 独立重写)', ref: 'styles/one-bit-dither' },
    defaultDuration: 3.5,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'inkColor', label: '暗点颜色', type: 'color', default: '#14171c' },
      { key: 'lightColor', label: '亮底颜色', type: 'color', default: '#ebe7da' },
      { key: 'pixelSize', label: '点阵粒度', type: 'number', default: 5, min: 3, max: 12, step: 1 },
      { key: 'bias', label: '明暗阈值偏移', type: 'number', default: 0.0, min: -0.35, max: 0.35, step: 0.05 },
    ],
    render({ ctx: c, width: W, height: H, sceneA, transparent, params }) {
      const cols = Math.max(80, Math.round(W / params.pixelSize));
      const rows = Math.max(60, Math.round(H / params.pixelSize));
      const lum = sceneA ? lumaGrid(sceneA, cols, rows) : null;

      const off = scratch('dither_1b', cols, rows);
      const og = off.getContext('2d');
      const im = og.createImageData(cols, rows);
      const d = im.data;
      const [ir, ig, ib] = hex(params.inkColor);
      const [lr, lg, lb] = hex(params.lightColor);

      for (let y = 0; y < rows; y++) {
        for (let x = 0; x < cols; x++) {
          const i = y * cols + x;
          const v = lum
            ? lum[i]
            : clamp(0.18 + 0.72 * Math.hypot((x / cols - 0.5) * 1.6, (y / rows - 0.5) * 1.6));
          const thr = BAYER_8[(y & 7) * 8 + (x & 7)];
          const isInk = (v + params.bias) < thr;
          const o = i * 4;
          if (isInk) {
            d[o] = ir; d[o + 1] = ig; d[o + 2] = ib; d[o + 3] = transparent ? 165 : 255;
          } else {
            d[o] = lr; d[o + 1] = lg; d[o + 2] = lb; d[o + 3] = transparent ? 0 : 255;
          }
        }
      }
      og.putImageData(im, 0, 0);

      c.save();
      c.imageSmoothingEnabled = false;
      c.drawImage(off, 0, 0, W, H);
      c.restore();
    },
  },

  // 5. CRT 荧光三点遮罩质感
  {
    id: 'tex.crt-phosphor',
    track: 'code',
    category: 'texture',
    name: 'CRT 荧光三点遮罩',
    nameEn: 'CRT Phosphor Grille & Scanline',
    description: 'RGB 荧光竖栅 + 柔和 3px 扫描线 + 显像管四角暗角，忠实还原老电视屏幕质感',
    tags: ['质感', 'CRT', '扫描线', '荧光栅', '复古', '透明叠层'],
    source: { type: 'inspired', origin: 'lemo-opuscar (MIT 代码概念启发 · 独立重写)', ref: 'core/post/crt.js' },
    defaultDuration: 3.5,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'scanAlpha', label: '扫描线浓度', type: 'number', default: 0.24, min: 0.08, max: 0.5, step: 0.04 },
      { key: 'grilleAlpha', label: '荧光栅浓度', type: 'number', default: 0.16, min: 0.04, max: 0.4, step: 0.02 },
      { key: 'cornerDark', label: '弧角暗边', type: 'number', default: 0.54, min: 0.1, max: 0.85, step: 0.04 },
    ],
    render({ ctx: c, width: W, height: H, sceneA, transparent, params }) {
      if (!transparent && sceneA) c.drawImage(sceneA, 0, 0, W, H);

      // Build crisp 6x6 repeatable RGB phosphor aperture grille + scanline tile
      const tile = scratch('crt_tile', 6, 6);
      const tg = tile.getContext('2d');
      tg.fillStyle = rgba('#ff4040', params.grilleAlpha);
      tg.fillRect(0, 0, 2, 6);
      tg.fillStyle = rgba('#40ff68', params.grilleAlpha);
      tg.fillRect(2, 0, 2, 6);
      tg.fillStyle = rgba('#4094ff', params.grilleAlpha);
      tg.fillRect(4, 0, 2, 6);
      tg.fillStyle = rgba('#000000', params.scanAlpha);
      tg.fillRect(0, 3, 6, 2);

      c.save();
      c.fillStyle = c.createPattern(tile, 'repeat');
      c.fillRect(0, 0, W, H);
      c.restore();

      // CRT corner shadow curve
      drawVignette(c, W, H, params.cornerDark, '4,6,8');
    },
  },

  // 6. 彩铅定向排线质感
  {
    id: 'tex.pencil-hatch',
    track: 'code',
    category: 'texture',
    name: '彩铅定向排线质感',
    nameEn: 'Directional Pencil Hatching',
    description: '依据画面明暗自动在暗部叠画斜向手绘排线，深暗区域自动交叉排线加密',
    tags: ['质感', '排线', '彩铅', '素描', '手绘', '透明叠层'],
    source: { type: 'inspired', origin: 'anidoodle (Apache-2.0 概念启发 · 独立重写)', ref: 'engine/src/canvas-core/colouredPencil.ts' },
    defaultDuration: 3.5,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'strokeColor', label: '铅笔色', type: 'color', default: '#302b28' },
      { key: 'paperColor', label: '画纸色', type: 'color', default: '#f3ecdc' },
      { key: 'spacing', label: '排线密度', type: 'number', default: 20, min: 12, max: 34, step: 2 },
    ],
    render({ ctx: c, width: W, height: H, sceneA, transparent, params }) {
      const u = Math.min(W, H) / 1080;
      const cell = Math.max(12, params.spacing * u);
      const cols = Math.ceil(W / cell);
      const rows = Math.ceil(H / cell);
      const lum = sceneA ? lumaGrid(sceneA, cols, rows) : null;

      if (!transparent) {
        c.fillStyle = params.paperColor;
        c.fillRect(0, 0, W, H);
      }

      const r = rng(142);
      c.save();
      c.strokeStyle = params.strokeColor;
      c.lineCap = 'round';
      for (let ry = 0; ry < rows; ry++) {
        for (let rx = 0; rx < cols; rx++) {
          const cx = rx * cell + cell / 2;
          const cy = ry * cell + cell / 2;
          const v = lum
            ? lum[ry * cols + rx]
            : clamp(0.25 + 0.65 * Math.hypot((cx - W / 2) / (W * 0.6), (cy - H / 2) / (H * 0.6)));
          const dark = 1 - v;
          if (dark < 0.25) continue;
          const len = cell * 0.72;
          c.globalAlpha = clamp((dark - 0.1) * 0.78);
          c.lineWidth = Math.max(1.2, (1.6 + dark * 2.2) * u);
          const jitter = (r() - 0.5) * 3 * u;
          c.beginPath();
          c.moveTo(cx - len * 0.55 + jitter, cy + len * 0.55);
          c.lineTo(cx + len * 0.55 + jitter, cy - len * 0.55);
          c.stroke();

          // Cross-hatch only deep shadows
          if (dark > 0.62) {
            c.beginPath();
            c.moveTo(cx - len * 0.5, cy - len * 0.45 + jitter);
            c.lineTo(cx + len * 0.5, cy + len * 0.45 + jitter);
            c.stroke();
          }
        }
      }
      c.restore();
    },
  },

  // 7. 针管笔点画质感
  {
    id: 'tex.stipple',
    track: 'code',
    category: 'texture',
    name: '针管笔点画质感',
    nameEn: 'Technical Pen Stipple Screen',
    description: '只用细小墨点疏密塑形，完全不用线条，科学插图与博物手稿典雅韵味',
    tags: ['质感', '点画', '针管笔', '博物', '手绘', '透明叠层'],
    source: { type: 'inspired', origin: 'anidoodle (Apache-2.0 概念启发 · 独立重写)', ref: 'engine/src/canvas-core/stipple.ts' },
    defaultDuration: 3.5,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'inkColor', label: '墨点颜色', type: 'color', default: '#191612' },
      { key: 'paperColor', label: '纸底颜色', type: 'color', default: '#fbf8f1' },
      { key: 'dotCount', label: '点阵密度', type: 'number', default: 12000, min: 3000, max: 18000, step: 1000 },
    ],
    render({ ctx: c, width: W, height: H, sceneA, transparent, params }) {
      const u = Math.min(W, H) / 1080;
      const cols = 128;
      const rows = Math.max(48, Math.round(cols * (H / W)));
      const lum = sceneA ? lumaGrid(sceneA, cols, rows) : null;

      if (!transparent) {
        c.fillStyle = params.paperColor;
        c.fillRect(0, 0, W, H);
      }

      const r = rng(20269);
      const buckets = [[], [], []];
      for (let i = 0; i < params.dotCount; i++) {
        const px = r() * W;
        const py = r() * H;
        const gx = Math.min(cols - 1, Math.floor((px / W) * cols));
        const gy = Math.min(rows - 1, Math.floor((py / H) * rows));
        const v = lum
          ? lum[gy * cols + gx]
          : clamp(0.2 + 0.72 * Math.hypot((px - W / 2) / (W * 0.58), (py - H / 2) / (H * 0.58)));
        const dark = 1 - v;
        if (r() > dark * 1.15) continue;
        const rad = (2.1 + r() * 2.2) * u;
        const a = 0.55 + r() * 0.4;
        const bIdx = a < 0.68 ? 0 : a < 0.82 ? 1 : 2;
        buckets[bIdx].push(px, py, rad);
      }

      const alphas = [0.55, 0.75, 0.95];
      c.save();
      c.fillStyle = params.inkColor;
      for (let b = 0; b < 3; b++) {
        const pts = buckets[b];
        if (!pts.length) continue;
        c.globalAlpha = alphas[b];
        c.beginPath();
        for (let j = 0; j < pts.length; j += 3) {
          const px = pts[j];
          const py = pts[j + 1];
          const rad = pts[j + 2];
          c.moveTo(px + rad, py);
          c.arc(px, py, rad, 0, Math.PI * 2);
        }
        c.fill();
      }
      c.restore();
    },
  },

  // 8. 水彩洇边颜料沉积
  {
    id: 'tex.watercolor-bleed',
    track: 'code',
    category: 'texture',
    name: '水彩洇边与颜料沉积',
    nameEn: 'Watercolor Edge Bleed Wash',
    description: '多层低不透明度有机色斑叠加 + 水痕深边缘沉淀，打造通透温润的水彩手绘氛围',
    tags: ['质感', '水彩', '洇边', '晕染', '手绘', '透明叠层'],
    source: { type: 'inspired', origin: 'anidoodle (Apache-2.0 概念启发 · 独立重写) / lemo-opuscar (MIT 代码概念启发 · 独立重写)', ref: 'dreamGlaze.ts / watercolor' },
    defaultDuration: 4.0,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'washA', label: '水彩色 A', type: 'color', default: '#2ec4b6' },
      { key: 'washB', label: '水彩色 B', type: 'color', default: '#e5a93c' },
      { key: 'washC', label: '水彩色 C', type: 'color', default: '#d97254' },
      { key: 'intensity', label: '晕染浓度', type: 'number', default: 0.42, min: 0.15, max: 0.85, step: 0.05 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      if (!transparent && sceneA) c.drawImage(sceneA, 0, 0, W, H);
      const u = Math.min(W, H) / 1080;
      const palette = [params.washA, params.washB, params.washC];
      const r = rng(3031);

      const drawBloom = (cx, cy, rad, col, alpha) => {
        c.save();
        c.globalCompositeOperation = transparent ? 'source-over' : 'multiply';
        c.beginPath();
        const segs = 32;
        const ph = r() * Math.PI * 2;
        for (let i = 0; i <= segs; i++) {
          const a = (i / segs) * Math.PI * 2;
          const n = 1 + 0.18 * Math.sin(a * 3 + ph + t * 0.25) + 0.08 * Math.cos(a * 7 - ph);
          const x = cx + Math.cos(a) * rad * n;
          const y = cy + Math.sin(a) * rad * n;
          i === 0 ? c.moveTo(x, y) : c.lineTo(x, y);
        }
        c.closePath();
        const rg = c.createRadialGradient(cx, cy, rad * 0.1, cx, cy, rad * 1.18);
        rg.addColorStop(0, rgba(col, alpha * 0.35));
        rg.addColorStop(0.75, rgba(col, alpha * 0.65));
        rg.addColorStop(0.95, rgba(col, alpha * 1.1));
        rg.addColorStop(1, rgba(col, 0));
        c.fillStyle = rg;
        c.fill();
        c.strokeStyle = rgba(col, alpha * 0.72);
        c.lineWidth = 3 * u;
        c.stroke();
        c.restore();
      };

      for (let i = 0; i < 6; i++) {
        const cx = W * (0.14 + r() * 0.72) + Math.sin(t * 0.4 + i) * 20 * u;
        const cy = H * (0.14 + r() * 0.72) + Math.cos(t * 0.35 + i) * 16 * u;
        const rad = (190 + r() * 210) * u;
        drawBloom(cx, cy, rad, palette[i % 3], params.intensity);
      }
    },
  },
];
