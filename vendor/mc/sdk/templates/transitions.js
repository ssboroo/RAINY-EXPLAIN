/**
 * erDuo-MotionCraft (MotionCraft Templates) — Transitions (19 executable templates, prefix: trans.*).
 * Copyright (c) 2026 耳朵Kerber — MIT License.
 * Transitions render from state.sceneA to state.sceneB across p in [0, 1].
 * Contains original and independently re-implemented Canvas2D templates referencing ideas from
 * huashu-art-motion (MIT), mg-styles-15 (MIT), anidoodle (Apache-2.0, modified/rewritten),
 * and lemo-opuscar (MIT code ideas only). See THIRD_PARTY_NOTICES.md and LICENSES/.
 */

import { clamp, lerp, seg, rgba, rng, hash } from '../core/math.js';
import { expoInOut, cubicInOut, cubicOut, backOut } from '../core/easing.js';
import { scratch, BAYER_4, roundRectPath } from '../core/canvas.js';
import { fontSpec } from '../core/stage.js';

export const TRANSITION_TEMPLATES = [
  // 1. 高速甩镜运动模糊
  {
    id: 'trans.whip-pan',
    track: 'code',
    category: 'transitions',
    name: '高速甩镜运动模糊',
    nameEn: 'Whip Pan Motion Blur',
    description: '高速平移并沿运动方向叠加动态模糊，短视频节奏切换与视线转移必备',
    tags: ['转场', '甩镜', '动态模糊', '快节奏'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'transitions.js (whip)' },
    defaultDuration: 0.72,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'direction', label: '甩镜方向', type: 'select', default: 'left', options: [{ label: '向左甩', value: 'left' }, { label: '向右甩', value: 'right' }, { label: '向上甩', value: 'up' }, { label: '向下甩', value: 'down' }] },
      { key: 'blurSamples', label: '模糊采样数', type: 'number', default: 10, min: 4, max: 16, step: 2 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const e = expoInOut(p);
      const speed = Math.sin(p * Math.PI);
      const horiz = params.direction === 'left' || params.direction === 'right';
      const sign = params.direction === 'left' || params.direction === 'up' ? -1 : 1;
      const dist = horiz ? W : H;
      const offA = e * dist * sign;
      const offB = offA - dist * sign;
      const blurLen = speed * dist * 0.14;
      const n = Math.max(4, Math.round(params.blurSamples));

      c.fillStyle = '#090a0d';
      c.fillRect(0, 0, W, H);
      for (let i = 0; i < n; i++) {
        const q = (i / (n - 1) - 0.5) * blurLen;
        const dx = horiz ? q : 0;
        const dy = horiz ? 0 : q;
        c.globalAlpha = i === 0 ? 1 : 0.34;
        c.drawImage(sceneA, horiz ? offA + dx : 0, horiz ? 0 : offA + dy, W, H);
        c.drawImage(sceneB, horiz ? offB + dx : 0, horiz ? 0 : offB + dy, W, H);
      }
      c.globalAlpha = 1;
    },
  },

  // 2. 中心钻入变焦
  {
    id: 'trans.zoom-through',
    track: 'code',
    category: 'transitions',
    name: '中心钻入变焦',
    nameEn: 'Logarithmic Zoom Through',
    description: '对数缩放穿入镜头中心，旧画面迅速拉满淡出，新画面由远及近精准接住',
    tags: ['转场', '变焦', '推入', '穿越'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'transitions.js (zoomThrough)' },
    defaultDuration: 0.9,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'zoomPower', label: '穿入倍率', type: 'number', default: 5.5, min: 2.5, max: 10, step: 0.5 },
      { key: 'focusX', label: '焦点 X (0-1)', type: 'number', default: 0.5, min: 0.2, max: 0.8, step: 0.05 },
      { key: 'focusY', label: '焦点 Y (0-1)', type: 'number', default: 0.5, min: 0.2, max: 0.8, step: 0.05 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const e = cubicInOut(p);
      const fx = W * params.focusX;
      const fy = H * params.focusY;
      const zA = Math.pow(params.zoomPower, e);
      const zB = Math.pow(1 / params.zoomPower, 1 - e);

      c.fillStyle = '#090a0d';
      c.fillRect(0, 0, W, H);

      // Incoming scene B rising from depth
      c.save();
      c.globalAlpha = clamp((p - 0.16) / 0.62);
      c.translate(fx, fy);
      c.scale(Math.max(0.1, zB), Math.max(0.1, zB));
      c.translate(-fx, -fy);
      c.drawImage(sceneB, 0, 0, W, H);
      c.restore();

      // Outgoing scene A rushing past camera
      const alphaA = 1 - seg(p, 0.22, 0.78);
      if (alphaA > 0.005) {
        c.save();
        c.globalAlpha = alphaA;
        c.translate(fx, fy);
        c.scale(zA, zA);
        c.translate(-fx, -fy);
        c.drawImage(sceneA, 0, 0, W, H);
        c.restore();
      }
    },
  },

  // 3. 电影炫光横扫
  {
    id: 'trans.flare-sweep',
    track: 'code',
    category: 'transitions',
    name: '电影炫光横扫',
    nameEn: 'Anamorphic Flare Sweep',
    description: '宽银幕暖金高光柱横扫全屏并在光峰处完成无缝切镜，电影预告片质感',
    tags: ['转场', '炫光', '光效', '电影感', '通用'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'transitions.js (flareSweep)' },
    defaultDuration: 0.95,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'color', label: '炫光色调', type: 'color', default: '#ffc86e' },
      { key: 'intensity', label: '光强峰值', type: 'number', default: 1.0, min: 0.4, max: 1.5, step: 0.05 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const e = cubicInOut(p);
      const sx = lerp(-W * 0.25, W * 1.25, e);
      const peak = Math.sin(p * Math.PI);

      // Reveal B strictly behind the sweep bar
      c.drawImage(sceneA, 0, 0, W, H);
      c.save();
      c.beginPath();
      c.rect(0, 0, Math.max(0, sx), H);
      c.clip();
      c.drawImage(sceneB, 0, 0, W, H);
      c.restore();

      // Additive sweeping flare beam
      c.save();
      c.globalCompositeOperation = 'lighter';
      const bw = W * 0.34;
      const g = c.createLinearGradient(sx - bw, 0, sx + bw, 0);
      g.addColorStop(0, rgba(params.color, 0));
      g.addColorStop(0.38, rgba(params.color, 0.35 * peak * params.intensity));
      g.addColorStop(0.5, rgba('#fffaf0', 0.95 * peak * params.intensity));
      g.addColorStop(0.62, rgba(params.color, 0.35 * peak * params.intensity));
      g.addColorStop(1, rgba(params.color, 0));
      c.fillStyle = g;
      c.fillRect(sx - bw, 0, bw * 2, H);

      // Horizontal anamorphic streak
      const hg = c.createLinearGradient(0, H * 0.42, 0, H * 0.58);
      hg.addColorStop(0, 'rgba(255,248,220,0)');
      hg.addColorStop(0.5, rgba('#ffffff', 0.45 * peak * params.intensity));
      hg.addColorStop(1, 'rgba(255,248,220,0)');
      c.fillStyle = hg;
      c.fillRect(0, H * 0.42, W, H * 0.16);
      c.restore();
    },
  },

  // 4. 圣光迸发过渡
  {
    id: 'trans.god-rays-dissolve',
    track: 'code',
    category: 'transitions',
    name: '圣光迸发过渡',
    nameEn: 'God Rays Radiant Dissolve',
    description: '辐射金色神光从焦点迸发，光芒最盛处由旧画溶入新画，适合史诗、揭秘与转折段落',
    tags: ['转场', '圣光', '光束', '史诗', '叠化'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'transitions.js (godRays)' },
    defaultDuration: 1.25,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'color', label: '圣光颜色', type: 'color', default: '#ffd984' },
      { key: 'rays', label: '光芒数量', type: 'number', default: 28, min: 12, max: 48, step: 4 },
      { key: 'originX', label: '光源 X', type: 'number', default: 0.5, min: 0.1, max: 0.9, step: 0.05 },
      { key: 'originY', label: '光源 Y', type: 'number', default: 0.38, min: 0.1, max: 0.9, step: 0.05 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const cx = W * params.originX;
      const cy = H * params.originY;
      const glow = Math.sin(Math.PI * Math.pow(clamp(p), 0.7));

      c.drawImage(sceneA, 0, 0, W, H);
      c.save();
      c.globalAlpha = cubicOut(seg(p, 0.12, 0.68));
      c.drawImage(sceneB, 0, 0, W, H);
      c.restore();

      c.save();
      c.globalCompositeOperation = 'lighter';
      const maxR = Math.hypot(W, H) * 0.95;
      const rg = c.createRadialGradient(cx, cy, 0, cx, cy, maxR * 0.6);
      rg.addColorStop(0, rgba('#fff8e6', 0.9 * glow));
      rg.addColorStop(0.35, rgba(params.color, 0.42 * glow));
      rg.addColorStop(1, rgba(params.color, 0));
      c.fillStyle = rg;
      c.fillRect(0, 0, W, H);

      const r = rng(15);
      const rot = p * 0.42;
      for (let i = 0; i < params.rays; i++) {
        const a = (i / params.rays) * Math.PI * 2 + rot + r() * 0.08;
        const wd = 0.008 + r() * 0.018;
        const al = glow * (0.22 + r() * 0.42);
        c.fillStyle = rgba(params.color, al);
        c.beginPath();
        c.moveTo(cx, cy);
        c.lineTo(cx + Math.cos(a - wd) * maxR, cy + Math.sin(a - wd) * maxR);
        c.lineTo(cx + Math.cos(a + wd) * maxR, cy + Math.sin(a + wd) * maxR);
        c.closePath();
        c.fill();
      }
      c.restore();
    },
  },

  // 5. 水墨晕染扩散
  {
    id: 'trans.ink-bloom',
    track: 'code',
    category: 'transitions',
    name: '水墨晕染扩散',
    nameEn: 'Ink Wash Bloom Reveal',
    description: '多源有机墨团在宣纸上晕开吞没旧画并透出新画，国风/人文/历史题材绝配',
    tags: ['转场', '水墨', '国风', '晕染', '人文'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'transitions.js (inkBloom)' },
    defaultDuration: 1.3,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'inkColor', label: '墨边颜色', type: 'color', default: '#1f2328' },
      { key: 'drops', label: '墨滴源数', type: 'number', default: 5, min: 1, max: 9, step: 1 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      c.drawImage(sceneA, 0, 0, W, H);
      const r = rng(309);
      const maxD = Math.hypot(W, H) * 0.72;
      const e = cubicOut(p);

      // Build organic overlapping ink blot mask
      const mask = scratch('ink_mask', W, H);
      const mg = mask.getContext('2d');
      mg.fillStyle = '#000';
      const sources = [];
      for (let i = 0; i < params.drops; i++) {
        sources.push({
          x: i === 0 ? W * 0.5 : W * (0.14 + r() * 0.72),
          y: i === 0 ? H * 0.5 : H * (0.14 + r() * 0.72),
          delay: i === 0 ? 0 : r() * 0.25,
          phase: r() * Math.PI * 2,
        });
      }

      const drawBlot = (g, s, rad) => {
        if (rad <= 2) return;
        g.beginPath();
        const segs = 32;
        for (let k = 0; k <= segs; k++) {
          const a = (k / segs) * Math.PI * 2;
          const n = 1 + 0.16 * Math.sin(a * 3 + s.phase) + 0.09 * Math.sin(a * 7 - s.phase * 1.4);
          const px = s.x + Math.cos(a) * rad * n;
          const py = s.y + Math.sin(a) * rad * n;
          k === 0 ? g.moveTo(px, py) : g.lineTo(px, py);
        }
        g.closePath();
        g.fill();
      };

      // Outer faint ink rim slightly larger than reveal mask
      if (p < 0.94) {
        c.save();
        c.globalAlpha = 0.48 * (1 - seg(p, 0.7, 1));
        c.fillStyle = params.inkColor;
        sources.forEach((s) => {
          const q = clamp((e - s.delay) / (1 - s.delay));
          drawBlot(c, s, q * maxD * 1.07);
        });
        c.restore();
      }

      // Draw sceneB masked inside ink spread
      mg.clearRect(0, 0, W, H);
      sources.forEach((s) => {
        const q = clamp((e - s.delay) / (1 - s.delay));
        drawBlot(mg, s, q * maxD * 1.03);
      });
      mg.globalCompositeOperation = 'source-in';
      mg.drawImage(sceneB, 0, 0, W, H);
      c.drawImage(mask, 0, 0);

      if (p > 0.9) {
        c.save();
        c.globalAlpha = seg(p, 0.9, 1);
        c.drawImage(sceneB, 0, 0, W, H);
        c.restore();
      }
    },
  },

  // 6. 羊皮纸立体翻页
  {
    id: 'trans.page-turn',
    track: 'code',
    category: 'transitions',
    name: '羊皮纸立体翻页',
    nameEn: 'Parchment Page Turn',
    description: '带背面旧画透印、圆柱高光阴影与卷边投影的经典翻页，书籍/史料/故事章回感',
    tags: ['转场', '翻页', '羊皮纸', '书本', '历史'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'transitions.js (pageTurn)' },
    defaultDuration: 1.15,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'paperColor', label: '页背底色', type: 'color', default: '#e9dcc0' },
      { key: 'curlWidth', label: '卷边宽度', type: 'number', default: 260, min: 140, max: 420, step: 20 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const e = cubicInOut(p);
      const band = (params.curlWidth * Math.min(W, H)) / 1080;
      const x = lerp(W + band, -band * 1.35, e);

      c.drawImage(sceneB, 0, 0, W, H);

      // Un-turned left portion of sceneA
      c.save();
      c.beginPath();
      c.rect(0, 0, Math.max(0, x - band * 0.12), H);
      c.clip();
      c.drawImage(sceneA, 0, 0, W, H);
      c.restore();

      // Curled page back
      c.save();
      c.beginPath();
      c.rect(x - band * 0.12, 0, band, H);
      c.clip();
      c.fillStyle = params.paperColor;
      c.fillRect(x - band * 0.12, 0, band, H);

      // Mirrored ghost of sceneA showing through paper
      c.globalAlpha = 0.2;
      c.save();
      c.translate(2 * x + band * 0.72, 0);
      c.scale(-1, 1);
      c.drawImage(sceneA, 0, 0, W, H);
      c.restore();
      c.globalAlpha = 1;

      const cg = c.createLinearGradient(x - band * 0.12, 0, x + band * 0.88, 0);
      cg.addColorStop(0, 'rgba(55,36,18,0.48)');
      cg.addColorStop(0.2, 'rgba(255,248,232,0.28)');
      cg.addColorStop(0.58, 'rgba(110,82,45,0.14)');
      cg.addColorStop(1, 'rgba(35,22,10,0.58)');
      c.fillStyle = cg;
      c.fillRect(x - band * 0.12, 0, band, H);
      c.restore();

      // Cast shadow on incoming sceneB
      const sg = c.createLinearGradient(x + band * 0.88, 0, x + band * 0.88 + 90, 0);
      sg.addColorStop(0, 'rgba(20,14,8,0.38)');
      sg.addColorStop(1, 'rgba(20,14,8,0)');
      c.fillStyle = sg;
      c.fillRect(x + band * 0.88, 0, 90, H);
    },
  },

  // 7. 3D 立方体转面
  {
    id: 'trans.cube-rotate',
    track: 'code',
    category: 'transitions',
    name: '3D 立方体转面',
    nameEn: '3D Cube Rotation',
    description: '透视条带切片近似 3D 立方体旋转切换，带侧面明暗衰减，立体硬朗',
    tags: ['转场', '3D', '立方体', '立体'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'transitions.js (cube)' },
    defaultDuration: 0.95,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'bgColor', label: '深底色', type: 'color', default: '#0b0c10' },
      { key: 'perspective', label: '透视强度', type: 'number', default: 0.2, min: 0.08, max: 0.34, step: 0.02 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const e = cubicInOut(p);
      const th = (e * Math.PI) / 2;
      c.fillStyle = params.bgColor;
      c.fillRect(0, 0, W, H);

      const drawFace = (img, ang, side) => {
        const w = W * Math.cos(ang);
        if (w < 2) return;
        const N = 48;
        const k = params.perspective * Math.sin(ang);
        for (let i = 0; i < N; i++) {
          const u0 = i / N;
          const far = side === 'left' ? 1 - u0 : u0;
          const hh = H * (1 - k * far);
          const x = side === 'left' ? u0 * w : W - w + u0 * w;
          c.drawImage(img, u0 * W, 0, W / N + 1, H, x, (H - hh) / 2, w / N + 1, hh);
        }
        c.fillStyle = `rgba(0,0,0,${(0.58 * Math.sin(ang)).toFixed(3)})`;
        c.fillRect(side === 'left' ? 0 : W - w, 0, w, H);
      };

      drawFace(sceneA, th, 'left');
      drawFace(sceneB, Math.PI / 2 - th, 'right');
    },
  },

  // 8. 马赛克小砖波纹翻面
  {
    id: 'trans.mosaic-flip',
    track: 'code',
    category: 'transitions',
    name: '马赛克小砖波纹翻面',
    nameEn: 'Mosaic Tile Flip Wave',
    description: '矩阵瓷砖自焦点向外波纹扩散翻转，翻面瞬间露出深色砖背，精致几何节奏',
    tags: ['转场', '马赛克', '翻面', '波纹', '几何'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'transitions.js (mosaic)' },
    defaultDuration: 1.25,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'cols', label: '横向砖数', type: 'number', default: 20, min: 10, max: 36, step: 2 },
      { key: 'backColor', label: '砖背深色', type: 'color', default: '#221a14' },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const cols = Math.round(params.cols);
      const rows = Math.max(6, Math.round(cols * (H / W) * 0.9));
      const tw = W / cols;
      const th = H / rows;
      const ox = W * 0.35;
      const oy = H * 0.62;
      const maxD = Math.hypot(W, H) * 0.85;

      c.drawImage(sceneA, 0, 0, W, H);
      for (let ry = 0; ry < rows; ry++) {
        for (let rx = 0; rx < cols; rx++) {
          const x = rx * tw;
          const y = ry * th;
          const d = Math.hypot(x + tw / 2 - ox, y + th / 2 - oy) / maxD;
          const delay = clamp(d * 0.65 + hash(rx * 13 + ry * 37, 11) * 0.2);
          const q = (p - delay * 0.72) / 0.26;
          if (q <= 0) continue;
          if (q >= 1) {
            c.drawImage(sceneB, x, y, tw + 0.5, th + 0.5, x, y, tw + 0.5, th + 0.5);
            continue;
          }
          const sx = Math.abs(Math.cos(q * Math.PI));
          c.fillStyle = '#0e0c0a';
          c.fillRect(x, y, tw + 0.5, th + 0.5);
          const fw = tw * sx;
          if (q > 0.5) {
            c.drawImage(sceneB, x, y, tw, th, x + (tw - fw) / 2, y, fw, th + 0.5);
          } else {
            c.fillStyle = params.backColor;
            c.fillRect(x + (tw - fw) / 2, y + 1, fw, th - 2);
          }
        }
      }
    },
  },

  // 9. 多色带错峰擦除
  {
    id: 'trans.color-bands-wipe',
    track: 'code',
    category: 'transitions',
    name: '多色带错峰擦除',
    nameEn: 'Staggered Color Bands Wipe',
    description: '三条高辨识度斜切色带错峰高速横扫揭开新画，适合综艺、科技评测与轻快卡点',
    tags: ['转场', '色带', '擦除', '卡点', '综艺'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'transitions.js (bands)' },
    defaultDuration: 0.78,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'color1', label: '色带 1', type: 'color', default: '#e5a93c' },
      { key: 'color2', label: '色带 2', type: 'color', default: '#f4efe2' },
      { key: 'color3', label: '色带 3', type: 'color', default: '#1f2630' },
      { key: 'skew', label: '斜切幅度', type: 'number', default: 220, min: 0, max: 360, step: 20 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const sk = (params.skew * W) / 1920;
      const bandColors = [params.color1, params.color2, params.color3];

      // Base image switches right behind leading wipe
      const midP = cubicInOut(seg(p, 0.24, 0.84));
      const cutX = lerp(-sk - 20, W + sk + 20, midP);

      c.drawImage(sceneA, 0, 0, W, H);
      c.save();
      c.beginPath();
      c.moveTo(0, 0);
      c.lineTo(cutX + sk, 0);
      c.lineTo(cutX, H);
      c.lineTo(0, H);
      c.closePath();
      c.clip();
      c.drawImage(sceneB, 0, 0, W, H);
      c.restore();

      // Sweeping color bands
      bandColors.forEach((col, i) => {
        const bp = cubicInOut(seg(p, i * 0.08, 0.68 + i * 0.08));
        const bw = W * (0.28 - i * 0.05);
        const x = lerp(-bw - sk - 40, W + sk + 40, bp);
        c.fillStyle = col;
        c.beginPath();
        c.moveTo(x + sk, 0);
        c.lineTo(x + bw + sk, 0);
        c.lineTo(x + bw, H);
        c.lineTo(x, H);
        c.closePath();
        c.fill();
      });
    },
  },

  // 10. 景深模糊推入
  {
    id: 'trans.blur-push',
    track: 'code',
    category: 'transitions',
    name: '景深模糊推入',
    nameEn: 'Depth-of-Field Blur Push',
    description: '旧画面虚化缩放退远，新画面从散焦缓缓清晰拉近，质感克制高级',
    tags: ['转场', '模糊', '景深', '高级', '科普'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'transitions.js (blurPush)' },
    defaultDuration: 0.9,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'maxBlur', label: '最大模糊 px', type: 'number', default: 28, min: 8, max: 48, step: 2 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const e = cubicInOut(p);
      const blurOut = Math.sin(clamp(p) * Math.PI) * params.maxBlur;
      c.fillStyle = '#090a0d';
      c.fillRect(0, 0, W, H);

      // Outgoing scene A softly retreating
      c.save();
      c.globalAlpha = 1 - e;
      if (blurOut > 0.5) c.filter = `blur(${blurOut.toFixed(1)}px)`;
      const sA = lerp(1, 0.92, e);
      c.translate(W / 2, H / 2);
      c.scale(sA, sA);
      c.drawImage(sceneA, -W / 2, -H / 2, W, H);
      c.restore();

      // Incoming scene B sharpening forward
      c.save();
      c.globalAlpha = e;
      if (blurOut > 0.5) c.filter = `blur(${((1 - e) * params.maxBlur).toFixed(1)}px)`;
      const sB = lerp(1.08, 1, e);
      c.translate(W / 2, H / 2);
      c.scale(sB, sB);
      c.drawImage(sceneB, -W / 2, -H / 2, W, H);
      c.restore();
    },
  },

  // 11. RGB 故障信号撕裂切镜
  {
    id: 'trans.glitch-rgb-cut',
    track: 'code',
    category: 'transitions',
    name: 'RGB 故障信号撕裂切镜',
    nameEn: 'RGB Glitch Signal Cut',
    description: '横向扫描撕裂 + 红青色差峰值偏移硬切，适合赛博、黑客、悬疑反转',
    tags: ['转场', '故障', 'RGB', '科技', '硬切'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 0.68,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'strength', label: '撕裂强度', type: 'number', default: 1.0, min: 0.4, max: 1.8, step: 0.1 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const peak = Math.sin(clamp(p) * Math.PI);
      const src = p < 0.5 ? sceneA : sceneB;
      const f = Math.floor(p * 18);
      const r = rng(f * 53 + 17);

      const off = scratch('trans_glitch', W, H);
      const og = off.getContext('2d');
      og.drawImage(src, 0, 0, W, H);

      c.fillStyle = '#07080b';
      c.fillRect(0, 0, W, H);

      // Slice horizontal tears
      const strips = 18;
      const sh = H / strips;
      for (let i = 0; i < strips; i++) {
        const dx = r() < 0.65 * peak ? (r() - 0.5) * 140 * peak * params.strength : 0;
        c.drawImage(off, 0, i * sh, W, sh + 1, dx, i * sh, W, sh + 1);
      }

      // Chromatic ghost pass
      if (peak > 0.18) {
        const shift = 28 * peak * params.strength;
        c.save();
        c.globalCompositeOperation = 'lighter';
        c.globalAlpha = 0.28 * peak;
        const rLayer = scratch('tg_r', W, H);
        const rg = rLayer.getContext('2d');
        rg.drawImage(off, 0, 0);
        rg.globalCompositeOperation = 'multiply';
        rg.fillStyle = '#ff284c';
        rg.fillRect(0, 0, W, H);
        c.drawImage(rLayer, -shift, 0);

        const bLayer = scratch('tg_b', W, H);
        const bg = bLayer.getContext('2d');
        bg.drawImage(off, 0, 0);
        bg.globalCompositeOperation = 'multiply';
        bg.fillStyle = '#2cf0ff';
        bg.fillRect(0, 0, W, H);
        c.drawImage(bLayer, shift, 0);
        c.restore();

        // Digital white scanbars
        for (let k = 0; k < 5; k++) {
          c.fillStyle = rgba('#ffffff', 0.25 + r() * 0.45 * peak);
          c.fillRect(0, r() * H, W, 3 + r() * 8);
        }
      }
    },
  },

  // 12. 经典圆圈光圈收放
  {
    id: 'trans.iris-circle-wipe',
    track: 'code',
    category: 'transitions',
    name: '经典圆圈光圈收放',
    nameEn: 'Classic Iris Circle Wipe',
    description: '带金色细环边框的复古光圈收拢展开，轻松聚焦新场景主角位置',
    tags: ['转场', '光圈', '圆形', '复古', '电影'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'transitions.js (iris)' },
    defaultDuration: 0.95,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'mode', label: '动画模式', type: 'select', default: 'expand', options: [{ label: '圆心扩开', value: 'expand' }, { label: '收合再开', value: 'close-open' }] },
      { key: 'ringColor', label: '圆环颜色', type: 'color', default: '#e5a93c' },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const cx = W / 2;
      const cy = H / 2;
      const maxR = Math.hypot(W / 2, H / 2) + 20;

      if (params.mode === 'expand') {
        const rad = cubicInOut(p) * maxR;
        c.drawImage(sceneA, 0, 0, W, H);
        c.save();
        c.beginPath();
        c.arc(cx, cy, Math.max(0, rad), 0, Math.PI * 2);
        c.clip();
        c.drawImage(sceneB, 0, 0, W, H);
        c.restore();
        if (p > 0.02 && p < 0.98) {
          c.strokeStyle = params.ringColor;
          c.lineWidth = 6 * (Math.min(W, H) / 1080);
          c.beginPath();
          c.arc(cx, cy, rad, 0, Math.PI * 2);
          c.stroke();
        }
      } else {
        c.fillStyle = '#07080b';
        c.fillRect(0, 0, W, H);
        const first = p < 0.5;
        const rad = first ? (1 - cubicInOut(p * 2)) * maxR : cubicInOut((p - 0.5) * 2) * maxR;
        c.save();
        c.beginPath();
        c.arc(cx, cy, Math.max(0, rad), 0, Math.PI * 2);
        c.clip();
        c.drawImage(first ? sceneA : sceneB, 0, 0, W, H);
        c.restore();
        c.strokeStyle = params.ringColor;
        c.lineWidth = 5 * (Math.min(W, H) / 1080);
        c.beginPath();
        c.arc(cx, cy, Math.max(0, rad), 0, Math.PI * 2);
        c.stroke();
      }
    },
  },

  // 13. 浮世绘巨浪横扫
  {
    id: 'trans.wave-ukiyoe',
    track: 'code',
    category: 'transitions',
    name: '浮世绘巨浪横扫',
    nameEn: 'Ukiyo-e Great Wave Sweep',
    description: 'S 形海浪带平行纹路与白沫浪爪横扫全屏，艺术科普与东方美学章回转场',
    tags: ['转场', '浮世绘', '海浪', '艺术', '东方'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'transitions.js (wave)' },
    defaultDuration: 1.2,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'waveColor', label: '浪体蓝色', type: 'color', default: '#1f3f8a' },
      { key: 'foamColor', label: '白沫颜色', type: 'color', default: '#fbf7ec' },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const e = cubicInOut(p);
      const u = Math.min(W, H) / 1080;
      const bw = 280 * u;
      const x0 = lerp(-bw - 140 * u, W + 240 * u, e);
      const edge = (y) => x0 + Math.sin((y / H) * Math.PI * 1.6 + 0.5) * 68 * u;

      c.drawImage(sceneA, 0, 0, W, H);

      // Reveal B to the left of the wave
      c.save();
      c.beginPath();
      c.moveTo(-10, 0);
      for (let y = 0; y <= H; y += 20) c.lineTo(edge(y) + 12, y);
      c.lineTo(-10, H);
      c.closePath();
      c.clip();
      c.drawImage(sceneB, 0, 0, W, H);
      c.restore();

      // Wave body
      c.save();
      c.beginPath();
      for (let y = 0; y <= H; y += 20) c.lineTo(edge(y), y);
      for (let y = H; y >= 0; y -= 20) c.lineTo(edge(y) + bw, y);
      c.closePath();
      c.fillStyle = params.waveColor;
      c.fill();
      c.clip();
      c.strokeStyle = 'rgba(170,205,245,0.72)';
      c.lineWidth = 6 * u;
      for (let k = 1; k < 7; k++) {
        c.beginPath();
        for (let y = 0; y <= H; y += 20) {
          c.lineTo(edge(y) + (k * bw) / 7 + Math.sin(y / 60 + k) * 6 * u, y);
        }
        c.stroke();
      }
      c.restore();

      // White foam claws on leading edge
      c.fillStyle = params.foamColor;
      c.strokeStyle = '#142347';
      c.lineWidth = 2 * u;
      for (let y = -20; y < H + 40; y += 54 * u) {
        const ex = edge(y) + bw;
        c.beginPath();
        c.moveTo(ex - 6 * u, y);
        c.quadraticCurveTo(ex + 38 * u, y + 6 * u, ex + 54 * u, y + 22 * u);
        c.quadraticCurveTo(ex + 28 * u, y + 28 * u, ex + 20 * u, y + 40 * u);
        c.quadraticCurveTo(ex + 8 * u, y + 46 * u, ex - 6 * u, y + 54 * u);
        c.closePath();
        c.fill();
        c.stroke();
      }

      // Spray droplets
      const r = rng(19);
      for (let i = 0; i < 64; i++) {
        const y = r() * H;
        const ex = edge(y) + bw + (28 + r() * 150) * u;
        c.globalAlpha = 0.85 * (1 - r() * 0.45);
        c.beginPath();
        c.arc(ex, y, (3 + r() * 6.5) * u, 0, Math.PI * 2);
        c.fill();
      }
      c.globalAlpha = 1;
    },
  },

  // 14. 胶片过曝灼烧闪白
  {
    id: 'trans.flash-burn-cut',
    track: 'code',
    category: 'transitions',
    name: '胶片过曝灼烧闪白',
    nameEn: 'Film Burn Flash Cut',
    description: '暖橘红胶片漏光边缘迅速蔓延过曝并完成无缝换镜，复古纪录片与旅行 Vlog 常用',
    tags: ['转场', '胶片', '漏光', '闪白', '复古', 'Vlog'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 0.72,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'burnColor', label: '灼烧主色', type: 'color', default: '#ff7d2e' },
      { key: 'peakBrightness', label: '峰值亮度', type: 'number', default: 1.0, min: 0.5, max: 1.3, step: 0.05 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const peak = Math.pow(Math.sin(clamp(p) * Math.PI), 0.75);
      c.drawImage(p < 0.5 ? sceneA : sceneB, 0, 0, W, H);

      c.save();
      c.globalCompositeOperation = 'lighter';
      const r1 = Math.hypot(W, H) * (0.45 + 0.55 * peak);
      const g1 = c.createRadialGradient(W * 0.18, H * 0.25, 0, W * 0.18, H * 0.25, r1);
      g1.addColorStop(0, rgba('#fff7d6', 0.92 * peak * params.peakBrightness));
      g1.addColorStop(0.32, rgba(params.burnColor, 0.75 * peak * params.peakBrightness));
      g1.addColorStop(0.75, rgba('#b82414', 0.35 * peak));
      g1.addColorStop(1, 'rgba(0,0,0,0)');
      c.fillStyle = g1;
      c.fillRect(0, 0, W, H);

      const g2 = c.createRadialGradient(W * 0.85, H * 0.78, 0, W * 0.85, H * 0.78, r1 * 0.85);
      g2.addColorStop(0, rgba('#fff2cc', 0.68 * peak * params.peakBrightness));
      g2.addColorStop(0.45, rgba(params.burnColor, 0.5 * peak));
      g2.addColorStop(1, 'rgba(0,0,0,0)');
      c.fillStyle = g2;
      c.fillRect(0, 0, W, H);
      c.restore();

      // Subtle white flash right across cut frame
      const flash = Math.pow(Math.max(0, 1 - Math.abs(p - 0.5) / 0.18), 2) * 0.55 * params.peakBrightness;
      if (flash > 0.01) {
        c.fillStyle = rgba('#fffaf0', flash);
        c.fillRect(0, 0, W, H);
      }
    },
  },

  // 15. 高速文字闪切转场
  {
    id: 'trans.text-flash-cuts',
    track: 'code',
    category: 'transitions',
    name: '高速文字闪切转场',
    nameEn: 'Strobe Text Flash Cut',
    description: '在两段画面之间极速闪过几张反差色冲击大字卡，非常适合节奏预告片与开场钩子',
    tags: ['转场', '文字闪切', '卡点', '快节奏', '预告'],
    source: { type: 'inspired', origin: 'lemo-opuscar (MIT 代码概念启发 · 独立重写)', ref: 'styles/text-flash-cuts/demo/main.js' },
    defaultDuration: 0.9,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'words', label: '闪切词(斜杠分隔)', type: 'text', default: 'WAIT/WATCH/NOW' },
      { key: 'accentColor', label: '反差撞色', type: 'color', default: '#e5a93c' },
      { key: 'darkColor', label: '深底卡色', type: 'color', default: '#0e1014' },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      if (p < 0.14) {
        c.drawImage(sceneA, 0, 0, W, H);
        return;
      }
      if (p > 0.86) {
        c.drawImage(sceneB, 0, 0, W, H);
        return;
      }
      const list = String(params.words || 'CUT/BOOM/GO').split('/').map((s) => s.trim()).filter(Boolean);
      const q = seg(p, 0.14, 0.86);
      const idx = Math.min(list.length - 1, Math.floor(q * list.length));
      const word = list[idx];
      const bg = idx % 2 === 0 ? params.darkColor : params.accentColor;
      const fg = idx % 2 === 0 ? '#f8f5ee' : '#121316';
      const u = Math.min(W, H) / 1080;

      c.fillStyle = bg;
      c.fillRect(0, 0, W, H);

      const localQ = (q * list.length) % 1;
      const sc = lerp(1.18, 1.0, cubicOut(localQ));
      c.save();
      c.translate(W / 2, H / 2);
      c.scale(sc, sc);
      c.font = fontSpec('display', Math.min(220 * u, (W * 0.82) / Math.max(2, word.length * 0.62)), '900');
      c.fillStyle = fg;
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.fillText(word, 0, 6 * u);
      c.restore();
    },
  },

  // 16. 撕纸毛边揭开转场
  {
    id: 'trans.paper-tear',
    track: 'code',
    category: 'transitions',
    name: '撕纸毛边揭开转场',
    nameEn: 'Torn Paper Edge Wipe',
    description: '锯齿手撕纸纤维白边从左向右撕开旧画面，附柔和投射阴影，拼贴与纪实风格神配',
    tags: ['转场', '撕纸', '拼贴', '手账', '复古'],
    source: { type: 'inspired', origin: 'mg-styles-15 (MIT) / anidoodle (Apache-2.0 概念启发 · 独立重写)', ref: 'demos/06-collage / scrapbook.ts' },
    defaultDuration: 0.95,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'fiberColor', label: '纸边纤维色', type: 'color', default: '#f4eee0' },
      { key: 'roughness', label: '锯齿粗犷度', type: 'number', default: 28, min: 10, max: 52, step: 4 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const e = cubicInOut(p);
      const u = Math.min(W, H) / 1080;
      const baseX = lerp(-60 * u, W + 60 * u, e);
      const r = rng(406);
      const pts = [];
      const steps = 38;
      for (let i = 0; i <= steps; i++) {
        const y = (i / steps) * H;
        const jag = ((r() - 0.5) * 2 + Math.sin(i * 1.9) * 0.45) * params.roughness * u;
        pts.push([baseX + jag, y]);
      }

      // Draw incoming sceneB underneath
      c.drawImage(sceneB, 0, 0, W, H);

      // Shadow cast by torn edge onto B
      c.save();
      c.beginPath();
      c.moveTo(W + 100, 0);
      pts.forEach(([x, y]) => c.lineTo(x + 12 * u, y));
      c.lineTo(W + 100, H);
      c.closePath();
      c.shadowColor = 'rgba(0,0,0,0.48)';
      c.shadowBlur = 24 * u;
      c.shadowOffsetX = -12 * u;
      c.fillStyle = params.fiberColor;
      c.fill();
      c.restore();

      // White deckled paper tear margin
      c.fillStyle = params.fiberColor;
      c.beginPath();
      c.moveTo(W + 100, 0);
      pts.forEach(([x, y]) => c.lineTo(x, y));
      c.lineTo(W + 100, H);
      c.closePath();
      c.fill();

      // Outgoing sceneA clipped cleanly inside the torn sheet
      c.save();
      c.beginPath();
      c.moveTo(W + 100, 0);
      pts.forEach(([x, y]) => c.lineTo(x + 22 * u, y));
      c.lineTo(W + 100, H);
      c.closePath();
      c.clip();
      c.drawImage(sceneA, 0, 0, W, H);
      c.restore();
    },
  },

  // 17. 半调网点扩散转场
  {
    id: 'trans.halftone-dissolve',
    track: 'code',
    category: 'transitions',
    name: '半调网点扩散转场',
    nameEn: 'Halftone Dot Matrix Dissolve',
    description: '斜向印刷网点从对角波纹依次胀大并吞没旧画面，漫画、报刊与潮流波普质感',
    tags: ['转场', '半调', '网点', '波普', '漫画'],
    source: { type: 'inspired', origin: 'anidoodle (Apache-2.0 概念启发 · 独立重写)', ref: 'engine/src/canvas-core/halftone.ts' },
    defaultDuration: 1.0,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'cellSize', label: '网点间距', type: 'number', default: 46, min: 26, max: 72, step: 4 },
      { key: 'angle', label: '波纹方向', type: 'select', default: 'diag', options: [{ label: '左上→右下', value: 'diag' }, { label: '中心向外', value: 'radial' }] },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const u = Math.min(W, H) / 1080;
      const cell = Math.max(18, params.cellSize * u);
      c.drawImage(sceneA, 0, 0, W, H);

      const mask = scratch('ht_trans_mask', W, H);
      const mg = mask.getContext('2d');
      mg.fillStyle = '#000';
      mg.beginPath();
      const cols = Math.ceil(W / cell) + 1;
      const rows = Math.ceil(H / cell) + 1;
      const maxR = cell * 0.78;
      let any = false;

      for (let ry = 0; ry < rows; ry++) {
        for (let rx = 0; rx < cols; rx++) {
          const cx = rx * cell + (ry % 2 === 0 ? 0 : cell * 0.5);
          const cy = ry * cell;
          const d = params.angle === 'radial'
            ? Math.hypot(cx - W / 2, cy - H / 2) / Math.hypot(W / 2, H / 2)
            : (cx / W + cy / H) * 0.5;
          const local = clamp((p * 1.42 - d * 0.78) / 0.42);
          if (local <= 0.01) continue;
          any = true;
          const rad = cubicOut(local) * maxR;
          mg.moveTo(cx + rad, cy);
          mg.arc(cx, cy, rad, 0, Math.PI * 2);
        }
      }
      if (any) {
        mg.fill();
        mg.globalCompositeOperation = 'source-in';
        mg.drawImage(sceneB, 0, 0, W, H);
        c.drawImage(mask, 0, 0);
      }
    },
  },

  // 18. Bayer 像素块有序消融
  {
    id: 'trans.pixel-dissolve',
    track: 'code',
    category: 'transitions',
    name: 'Bayer 像素块有序消融',
    nameEn: 'Bayer Ordered Pixel Dissolve',
    description: '按 4×4 Bayer 抖动阈值矩阵有序切出像素块，复古街机/数字美学无闪烁转场',
    tags: ['转场', '像素', '抖动', 'Bayer', '复古'],
    source: { type: 'inspired', origin: 'mg-styles-15 (MIT) / lemo-opuscar (MIT 代码概念启发 · 独立重写)', ref: 'demos/20-pixel / one-bit-dither' },
    defaultDuration: 0.95,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'blockSize', label: '像素块大小', type: 'number', default: 28, min: 14, max: 56, step: 4 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const u = Math.min(W, H) / 1080;
      const bs = Math.max(10, Math.round(params.blockSize * u));
      const cols = Math.ceil(W / bs);
      const rows = Math.ceil(H / bs);

      c.drawImage(sceneA, 0, 0, W, H);
      const mask = scratch('pixel_dissolve_mask', W, H);
      const mg = mask.getContext('2d');
      mg.fillStyle = '#000';
      let any = false;
      for (let ry = 0; ry < rows; ry++) {
        const y = ry * bs;
        const thrRow = (ry & 3) * 4;
        for (let rx = 0; rx < cols; rx++) {
          const thr = BAYER_4[thrRow + (rx & 3)];
          const bias = (rx / cols) * 0.52;
          if (p * 1.42 - bias > thr) {
            any = true;
            mg.fillRect(rx * bs, y, bs + 1, bs + 1);
          }
        }
      }
      if (any) {
        mg.globalCompositeOperation = 'source-in';
        mg.drawImage(sceneB, 0, 0, W, H);
        c.drawImage(mask, 0, 0);
      }
    },
  },

  // 19. 液态波浪擦除转场
  {
    id: 'trans.liquid-wipe',
    track: 'code',
    category: 'transitions',
    name: '液态波浪擦除转场',
    nameEn: 'Liquid Blob Wave Wipe',
    description: '多谐波流体边缘包裹有机液滴平滑横扫全屏，丝滑灵动的现代品牌动效转场',
    tags: ['转场', '液态', '流体', '波浪', '品牌'],
    source: { type: 'adapted', origin: 'mg-styles-15 (MIT)', ref: 'demos/07-liquid' },
    defaultDuration: 1.05,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'rimColor', label: '流体高光边色', type: 'color', default: '#f4c542' },
      { key: 'wobble', label: '流体波动幅度', type: 'number', default: 1.0, min: 0.4, max: 1.8, step: 0.1 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, sceneB, params }) {
      const e = cubicInOut(p);
      const u = Math.min(W, H) / 1080;
      const base = lerp(-180 * u, W + 220 * u, e);
      const amp = Math.sin(p * Math.PI) * 145 * u * params.wobble;
      const edgeX = (y) => {
        const k = y / H;
        return (
          base +
          Math.sin(k * Math.PI * 3 + p * 6.5) * amp * 0.65 +
          Math.sin(k * Math.PI * 7 - p * 9.0) * amp * 0.35
        );
      };

      c.drawImage(sceneA, 0, 0, W, H);

      // Colored rim stroke layer slightly ahead of clip
      c.save();
      c.beginPath();
      c.moveTo(-20, 0);
      for (let y = 0; y <= H; y += 16) c.lineTo(edgeX(y) + 18 * u, y);
      c.lineTo(-20, H);
      c.closePath();
      c.fillStyle = params.rimColor;
      c.fill();

      // Leading trailing liquid droplets
      if (p > 0.08 && p < 0.92) {
        for (let i = 0; i < 6; i++) {
          const dy = ((i + 0.5) / 6) * H + Math.sin(p * 5 + i * 2) * 32 * u;
          const dx = edgeX(dy) + (38 + Math.sin(p * 8 + i) * 28) * u;
          const dr = (10 + hash(i, 71) * 16) * u * Math.sin(p * Math.PI);
          c.beginPath();
          c.arc(dx, dy, dr, 0, Math.PI * 2);
          c.fill();
        }
      }
      c.restore();

      // Clipped incoming sceneB
      c.save();
      c.beginPath();
      c.moveTo(-20, 0);
      for (let y = 0; y <= H; y += 16) c.lineTo(edgeX(y), y);
      c.lineTo(-20, H);
      c.closePath();
      c.clip();
      c.drawImage(sceneB, 0, 0, W, H);
      c.restore();
    },
  },
];
