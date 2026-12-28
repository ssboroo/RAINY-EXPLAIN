/**
 * erDuo-MotionCraft (MotionCraft Templates) — Motion Graphics (19 executable templates, prefix: motion.*).
 * Copyright (c) 2026 耳朵Kerber — MIT License.
 * Contains original and independently re-implemented Canvas2D templates referencing ideas from
 * huashu-art-motion (MIT), vibe-knowledge-film (MIT), mg-styles-15 (MIT), anidoodle (Apache-2.0, modified/rewritten),
 * and lemo-opuscar (MIT code ideas only). See THIRD_PARTY_NOTICES.md and LICENSES/.
 * Built for deterministic rendering, alpha overlays, and clean integration into explainer videos.
 */

import { clamp, lerp, seg, ss, rgba, hex, mix, rng, hash, formatNumber } from '../core/math.js';
import {
  expoOut, cubicOut, cubicInOut, backOut, spring, step, lagged, thereAndBack, wiggle,
} from '../core/easing.js';
import { resolveStage, fontSpec } from '../core/stage.js';
import { roundRectPath, drawGlow, paperTile, scratch } from '../core/canvas.js';

function exitFade(t, duration, fout = 0.24) {
  return fout <= 0 ? 1 : 1 - ss(t, Math.max(0, duration - fout), duration);
}

export const MOTION_TEMPLATES = [
  // 1. 物理弹簧卡片弹出
  {
    id: 'motion.spring-pop-card',
    track: 'code',
    category: 'motion',
    name: '物理弹簧卡片弹出',
    nameEn: 'Spring Physics Pop Card',
    description: '基于 SwiftUI 阻尼模型的真实弹簧入场，支持 smooth / snappy / bouncy 三档手感',
    tags: ['动效', '弹簧', '卡片', 'UI', '透明叠层'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/motion.js (MO.spring)' },
    defaultDuration: 2.6,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'title', label: '卡片标题', type: 'text', default: '物理阻尼曲线' },
      { key: 'body', label: '说明文字', type: 'text', default: '非机械线性缩放，到位带自然回弹' },
      { key: 'feel', label: '弹簧手感', type: 'select', default: 'bouncy', options: [{ label: 'Q弹 bouncy', value: 'bouncy' }, { label: '利落 snappy', value: 'snappy' }, { label: '稳重 smooth', value: 'smooth' }] },
      { key: 'accent', label: '强调色', type: 'color', default: '#e5a93c' },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitFade(t, duration, 0.25);
      if (outA <= 0.001) return;

      const bounce = params.feel === 'bouncy' ? 0.34 : params.feel === 'snappy' ? 0.16 : 0;
      const sp = spring(t, { duration: 0.62, bounce });
      const scale = lerp(0.62, 1, sp);
      const dy = lerp(80 * u, 0, sp);

      const cw = Math.min(width - st.safeX * 2.2, 680 * u);
      const ch = 260 * u;

      c.save();
      c.globalAlpha = clamp(t / 0.1) * outA;
      c.translate(st.cx, st.cy + dy);
      c.scale(scale, scale);

      c.shadowColor = 'rgba(0,0,0,0.45)';
      c.shadowBlur = 46 * u;
      c.shadowOffsetY = 20 * u;
      c.fillStyle = 'rgba(18, 22, 29, 0.94)';
      c.strokeStyle = rgba(params.accent, 0.55);
      c.lineWidth = 2.5 * u;
      roundRectPath(c, -cw / 2, -ch / 2, cw, ch, 26 * u);
      c.fill();
      c.stroke();
      c.shadowColor = 'transparent';

      // Mini curve visualization icon
      const gx = -cw / 2 + 44 * u;
      const gy = -ch / 2 + 56 * u;
      const gw = 112 * u;
      const gh = 68 * u;
      c.fillStyle = rgba(params.accent, 0.12);
      roundRectPath(c, gx, gy, gw, gh, 14 * u);
      c.fill();
      c.strokeStyle = params.accent;
      c.lineWidth = 4 * u;
      c.lineCap = 'round';
      c.beginPath();
      for (let i = 0; i <= 24; i++) {
        const k = i / 24;
        const val = spring(k * 0.62, { duration: 0.62, bounce });
        const px = gx + 14 * u + k * (gw - 28 * u);
        const py = gy + gh - 16 * u - val * (gh - 34 * u);
        i === 0 ? c.moveTo(px, py) : c.lineTo(px, py);
      }
      c.stroke();

      c.textAlign = 'left';
      c.textBaseline = 'middle';
      c.font = fontSpec('sans', 42 * u, '800');
      c.fillStyle = '#f8f4ea';
      c.fillText(params.title, gx + gw + 28 * u, -24 * u);

      c.font = fontSpec('sans', 25 * u, '500');
      c.fillStyle = 'rgba(220,218,210,0.82)';
      c.fillText(params.body, gx, 58 * u);

      c.font = fontSpec('mono', 20 * u, '600');
      c.fillStyle = params.accent;
      c.fillText(`spring(feel: "${params.feel}", bounce: ${bounce})`, gx, 98 * u);

      c.restore();
    },
  },

  // 2. 12fps 拼贴纸片定格入场
  {
    id: 'motion.stopmotion-collage',
    track: 'code',
    category: 'motion',
    name: '12fps 拼贴纸片定格入场',
    nameEn: 'Stop-Motion Paper Collage',
    description: '一拍二（12fps）定格步进 + 纸纤维纹理 + 半透明胶带封角，Vox 调查桌标志质感',
    tags: ['动效', '拼贴', 'Vox', '定格', '纸片', '透明叠层'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/collage.js / MO.step' },
    defaultDuration: 2.8,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'heading', label: '纸条标题', type: 'text', default: 'CASE #07 · 关键证据' },
      { key: 'caption', label: '正文摘要', type: 'text', default: '定格帧率与纸纹把抽象概念钉在桌面上' },
      { key: 'paperColor', label: '纸张底色', type: 'color', default: '#f1e7d3' },
      { key: 'tapeColor', label: '胶带颜色', type: 'color', default: '#e5a93c' },
      { key: 'fps', label: '定格帧率', type: 'number', default: 12, min: 6, max: 24, step: 2 },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitFade(t, duration, 0.25);
      if (outA <= 0.001) return;

      const tq = step(t, params.fps);
      const inP = expoOut(seg(tq, 0, 0.5));
      const rot = -0.055 + (1 - inP) * 0.14 + Math.sin(tq * 3) * 0.006;
      const dx = (1 - inP) * -120 * u;
      const dy = (1 - inP) * -70 * u;

      const w = Math.min(width - st.safeX * 2.4, 720 * u);
      const h = 340 * u;
      const paper = paperTile(params.paperColor, 53);

      c.save();
      c.globalAlpha = clamp(tq / 0.08 + 0.01) * outA;
      c.translate(st.cx + dx, st.cy + dy);
      c.rotate(rot);

      // Soft physical drop shadow
      c.save();
      c.shadowColor = 'rgba(0,0,0,0.42)';
      c.shadowBlur = 32 * u;
      c.shadowOffsetX = 12 * u;
      c.shadowOffsetY = 18 * u;
      c.fillStyle = c.createPattern(paper, 'repeat');
      c.beginPath();
      // Slightly deckled hand-torn paper edge
      const r = rng(19);
      c.moveTo(-w / 2, -h / 2);
      for (let x = -w / 2; x <= w / 2; x += 28 * u) c.lineTo(x, -h / 2 + (r() - 0.5) * 6 * u);
      for (let y = -h / 2; y <= h / 2; y += 28 * u) c.lineTo(w / 2 + (r() - 0.5) * 6 * u, y);
      for (let x = w / 2; x >= -w / 2; x -= 28 * u) c.lineTo(x, h / 2 + (r() - 0.5) * 6 * u);
      for (let y = h / 2; y >= -h / 2; y -= 28 * u) c.lineTo(-w / 2 + (r() - 0.5) * 6 * u, y);
      c.closePath();
      c.fill();
      c.restore();

      // Highlight strip behind heading
      const hlP = expoOut(seg(tq, 0.35, 0.72));
      c.fillStyle = rgba(params.tapeColor, 0.55);
      c.fillRect(-w / 2 + 46 * u, -96 * u, (w - 92 * u) * hlP, 48 * u);

      c.textAlign = 'left';
      c.textBaseline = 'middle';
      c.font = fontSpec('mono', 30 * u, '800');
      c.fillStyle = '#1b1815';
      c.fillText(params.heading, -w / 2 + 54 * u, -72 * u);

      c.font = fontSpec('serif', 36 * u, '700');
      c.fillStyle = '#26201a';
      c.fillText(params.caption.slice(0, 14), -w / 2 + 54 * u, 16 * u);
      if (params.caption.length > 14) {
        c.fillText(params.caption.slice(14), -w / 2 + 54 * u, 70 * u);
      }

      // Corner masking tapes
      const drawTape = (tx, ty, ang) => {
        c.save();
        c.translate(tx, ty);
        c.rotate(ang);
        c.fillStyle = rgba(params.tapeColor, 0.72);
        c.fillRect(-62 * u, -18 * u, 124 * u, 36 * u);
        c.restore();
      };
      drawTape(-w / 2 + 20 * u, -h / 2 + 6 * u, -0.58);
      drawTape(w / 2 - 20 * u, h / 2 - 6 * u, -0.52);

      // Push pin dot
      c.fillStyle = '#c83c28';
      c.beginPath();
      c.arc(0, -h / 2 + 22 * u, 13 * u, 0, Math.PI * 2);
      c.fill();
      c.fillStyle = 'rgba(255,255,255,0.45)';
      c.beginPath();
      c.arc(-4 * u, -h / 2 + 18 * u, 4 * u, 0, Math.PI * 2);
      c.fill();

      c.restore();
    },
  },

  // 3. 毛玻璃卡片流光扫过
  {
    id: 'motion.glass-sheen-sweep',
    track: 'code',
    category: 'motion',
    name: '毛玻璃卡片流光扫过',
    nameEn: 'Glassmorphism Sheen Sweep',
    description: '高透边框卡片 + 斜向镜面高光扫过 + 微浮入场，适合发布会 UI 与产品卖点展示',
    tags: ['动效', '毛玻璃', '流光', '发布会', 'UI', '透明叠层'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/ui.js (sheen)' },
    defaultDuration: 2.8,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'badge', label: '顶标', type: 'text', default: 'PRO SPEC' },
      { key: 'title', label: '标题', type: 'text', default: '零构建 · 逐帧确定性' },
      { key: 'subtitle', label: '副标题', type: 'text', default: '任意时间戳跳转渲染，结果逐像素一致' },
      { key: 'accent', label: '高光色调', type: 'color', default: '#f4d58d' },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitFade(t, duration, 0.25);
      if (outA <= 0.001) return;

      const inP = expoOut(seg(t, 0, 0.52));
      const cw = Math.min(width - st.safeX * 2.2, 760 * u);
      const ch = 250 * u;
      const x = -cw / 2;
      const y = -ch / 2;

      c.save();
      c.globalAlpha = inP * outA;
      c.translate(st.cx, st.cy + (1 - inP) * 34 * u);

      // Soft shadow & frosted body
      c.save();
      c.shadowColor = 'rgba(0,0,0,0.42)';
      c.shadowBlur = 40 * u;
      c.shadowOffsetY = 18 * u;
      roundRectPath(c, x, y, cw, ch, 28 * u);
      const bg = c.createLinearGradient(x, y, x + cw, y + ch);
      bg.addColorStop(0, 'rgba(255,255,255,0.20)');
      bg.addColorStop(1, 'rgba(255,255,255,0.06)');
      c.fillStyle = bg;
      c.fill();
      c.restore();

      // Clipped diagonal sheen sweep
      c.save();
      roundRectPath(c, x, y, cw, ch, 28 * u);
      c.clip();
      const sweepP = seg(t, 0.35, 1.55);
      const sx = lerp(x - cw * 0.45, x + cw * 1.35, cubicInOut(sweepP));
      const sg = c.createLinearGradient(sx - 120 * u, 0, sx + 120 * u, 0);
      sg.addColorStop(0, 'rgba(255,255,255,0)');
      sg.addColorStop(0.5, rgba(params.accent, 0.42));
      sg.addColorStop(1, 'rgba(255,255,255,0)');
      c.fillStyle = sg;
      c.beginPath();
      c.moveTo(sx - 110 * u, y - 20 * u);
      c.lineTo(sx + 100 * u, y - 20 * u);
      c.lineTo(sx + 10 * u, y + ch + 20 * u);
      c.lineTo(sx - 200 * u, y + ch + 20 * u);
      c.closePath();
      c.fill();
      c.restore();

      // Glass rim highlight
      const rim = c.createLinearGradient(x, y, x + cw, y + ch);
      rim.addColorStop(0, 'rgba(255,255,255,0.72)');
      rim.addColorStop(0.45, rgba(params.accent, 0.25));
      rim.addColorStop(1, 'rgba(255,255,255,0.18)');
      roundRectPath(c, x, y, cw, ch, 28 * u);
      c.strokeStyle = rim;
      c.lineWidth = 2.5 * u;
      c.stroke();

      // Text content
      c.textAlign = 'left';
      c.textBaseline = 'middle';
      c.font = fontSpec('mono', 20 * u, '700');
      c.fillStyle = params.accent;
      c.fillText(params.badge, x + 48 * u, y + 60 * u);

      c.font = fontSpec('sans', 46 * u, '800');
      c.fillStyle = '#faf8f2';
      c.fillText(params.title, x + 48 * u, y + 128 * u);

      c.font = fontSpec('sans', 25 * u, '500');
      c.fillStyle = 'rgba(240,238,232,0.82)';
      c.fillText(params.subtitle, x + 48 * u, y + 188 * u);

      c.restore();
    },
  },

  // 4. 科技引导线标注动效
  {
    id: 'motion.callout-pointer',
    track: 'code',
    category: 'motion',
    name: '科技引导线标注动效',
    nameEn: 'Tech Callout Pointer Line',
    description: '脉冲锚点 + 折线动态生长 + 标签信息板展开，适合产品拆解、科普指认与实拍标注',
    tags: ['动效', '引导线', '标注', '科技', '科普', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 2.8,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'title', label: '标注名称', type: 'text', default: '主光方向 · 45°' },
      { key: 'detail', label: '参数说明', type: 'text', default: 'KEY LIGHT 3800K' },
      { key: 'accent', label: '引导线色', type: 'color', default: '#3df5ff' },
      { key: 'side', label: '展开方向', type: 'select', default: 'right', options: [{ label: '向右展开', value: 'right' }, { label: '向左展开', value: 'left' }] },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitFade(t, duration, 0.24);
      if (outA <= 0.001) return;

      const dir = params.side === 'left' ? -1 : 1;
      const ax = st.cx - dir * 180 * u;
      const ay = st.cy + 70 * u;
      const mx = ax + dir * 130 * u;
      const my = ay - 130 * u;
      const ex = mx + dir * 270 * u;
      const ey = my;

      c.save();
      c.globalAlpha = outA;

      // Pulsing anchor rings
      const pulse = (t * 1.15) % 1;
      c.strokeStyle = rgba(params.accent, (1 - pulse) * 0.72);
      c.lineWidth = 3 * u;
      c.beginPath();
      c.arc(ax, ay, (12 + pulse * 46) * u, 0, Math.PI * 2);
      c.stroke();

      c.fillStyle = params.accent;
      c.beginPath();
      c.arc(ax, ay, 10 * u, 0, Math.PI * 2);
      c.fill();
      c.strokeStyle = '#ffffff';
      c.lineWidth = 2.5 * u;
      c.stroke();

      // Two-segment polyline growing outward
      const l1 = expoOut(seg(t, 0.08, 0.36));
      const l2 = expoOut(seg(t, 0.32, 0.62));
      c.strokeStyle = params.accent;
      c.lineWidth = 4 * u;
      c.lineCap = 'round';
      c.lineJoin = 'round';
      c.beginPath();
      c.moveTo(ax, ay);
      if (l1 > 0) c.lineTo(lerp(ax, mx, l1), lerp(ay, my, l1));
      if (l2 > 0) c.lineTo(lerp(mx, ex, l2), lerp(my, ey, l2));
      c.stroke();

      // Info plate
      const cardP = expoOut(seg(t, 0.52, 0.88));
      if (cardP > 0) {
        c.save();
        c.globalAlpha = cardP * outA;
        const cw = 320 * u;
        const ch = 104 * u;
        const cx0 = dir > 0 ? mx + 6 * u : ex - 6 * u;
        const cy0 = my - ch - 10 * u;
        c.fillStyle = 'rgba(12,16,22,0.88)';
        c.strokeStyle = rgba(params.accent, 0.55);
        c.lineWidth = 2 * u;
        roundRectPath(c, cx0, cy0, cw, ch, 12 * u);
        c.fill();
        c.stroke();

        c.textAlign = 'left';
        c.textBaseline = 'middle';
        c.font = fontSpec('sans', 32 * u, '800');
        c.fillStyle = '#f8f5ee';
        c.fillText(params.title, cx0 + 24 * u, cy0 + 38 * u);
        c.font = fontSpec('mono', 20 * u, '600');
        c.fillStyle = params.accent;
        c.fillText(params.detail, cx0 + 24 * u, cy0 + 76 * u);
        c.restore();
      }

      c.restore();
    },
  },

  // 5. 短视频重音放射爆裂线
  {
    id: 'motion.radial-burst-accent',
    track: 'code',
    category: 'motion',
    name: '短视频重音放射爆裂线',
    nameEn: 'Radial Burst Accent Lines',
    description: '多组速度线与圆点弹性炸开，可叠加在花字、人物反应或重点物品四周制造爽感',
    tags: ['动效', '爆裂线', '漫画', '强调', '重音', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 1.1,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'rays', label: '射线数量', type: 'number', default: 14, min: 6, max: 28, step: 2 },
      { key: 'colorA', label: '主射线色', type: 'color', default: '#ffe14d' },
      { key: 'colorB', label: '辅助线色', type: 'color', default: '#ffffff' },
      { key: 'radius', label: '扩散半径', type: 'number', default: 1.0, min: 0.5, max: 1.5, step: 0.05 },
    ],
    render({ ctx: c, width, height, p, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      if (p <= 0 || p >= 1) return;

      const r = rng(2026);
      const innerP = expoOut(clamp(p * 1.45));
      const outerP = expoOut(clamp(p * 1.05));
      const alpha = 1 - ss(p, 0.58, 1);

      c.save();
      c.translate(st.cx, st.cy);
      c.globalAlpha = alpha;
      c.lineCap = 'round';

      const baseR = 340 * u * params.radius;
      for (let i = 0; i < params.rays; i++) {
        const ang = (i / params.rays) * Math.PI * 2 + (r() - 0.5) * 0.2;
        const lenScale = 0.72 + r() * 0.5;
        const r0 = lerp(65 * u, baseR * 0.92 * lenScale, innerP);
        const r1 = lerp(110 * u, baseR * 1.24 * lenScale, outerP);
        c.strokeStyle = i % 2 === 0 ? params.colorA : params.colorB;
        c.lineWidth = Math.max(2, (16 - p * 12) * u);
        c.beginPath();
        c.moveTo(Math.cos(ang) * r0, Math.sin(ang) * r0);
        c.lineTo(Math.cos(ang) * r1, Math.sin(ang) * r1);
        c.stroke();

        if (i % 3 === 0) {
          const dr = lerp(130 * u, baseR * 1.38 * lenScale, outerP);
          c.fillStyle = params.colorA;
          c.beginPath();
          c.arc(Math.cos(ang + 0.14) * dr, Math.sin(ang + 0.14) * dr, Math.max(1.5, 11 * u * (1 - p * 0.6)), 0, Math.PI * 2);
          c.fill();
        }
      }

      // Inner crisp pop ring
      if (p < 0.65) {
        const rp = expoOut(p / 0.65);
        c.strokeStyle = params.colorB;
        c.lineWidth = Math.max(1, 10 * u * (1 - rp));
        c.globalAlpha = alpha * (1 - rp) * 0.8;
        c.beginPath();
        c.arc(0, 0, lerp(30 * u, baseR * 0.78, rp), 0, Math.PI * 2);
        c.stroke();
      }

      c.restore();
    },
  },

  // 6. 科幻双环进度 HUD
  {
    id: 'motion.progress-ring-hud',
    track: 'code',
    category: 'motion',
    name: '科幻双环进度 HUD',
    nameEn: 'Dual-Ring Telemetry HUD',
    description: '反向旋转刻度外环 + 平滑生长进度弧 + 中心等宽百分比读数，科技测评与数据高光',
    tags: ['动效', 'HUD', '进度环', '科技', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 2.8,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'target', label: '目标百分比', type: 'number', default: 92, min: 10, max: 100, step: 1 },
      { key: 'label', label: '中心标签', type: 'text', default: 'SYNC READY' },
      { key: 'accent', label: '发光主色', type: 'color', default: '#3df5ff' },
      { key: 'secondary', label: '副环颜色', type: 'color', default: '#e5a93c' },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitFade(t, duration, 0.28);
      if (outA <= 0.001) return;

      const prog = expoOut(seg(t, 0.1, 1.55)) * (params.target / 100);
      const rad = 185 * u;

      c.save();
      c.translate(st.cx, st.cy);
      c.globalAlpha = ss(t, 0, 0.25) * outA;

      // Dark subtle disc backing
      c.fillStyle = 'rgba(10,14,18,0.62)';
      c.beginPath();
      c.arc(0, 0, rad + 42 * u, 0, Math.PI * 2);
      c.fill();

      // Rotating tick ring
      c.save();
      c.rotate(t * 0.45);
      for (let i = 0; i < 48; i++) {
        const ang = (i / 48) * Math.PI * 2;
        const major = i % 6 === 0;
        const r0 = rad + 18 * u;
        const r1 = rad + (major ? 36 : 26) * u;
        c.strokeStyle = major ? rgba(params.secondary, 0.85) : rgba('#ffffff', 0.28);
        c.lineWidth = (major ? 3.5 : 1.5) * u;
        c.beginPath();
        c.moveTo(Math.cos(ang) * r0, Math.sin(ang) * r0);
        c.lineTo(Math.cos(ang) * r1, Math.sin(ang) * r1);
        c.stroke();
      }
      c.restore();

      // Counter-rotating dashed inner ring
      c.save();
      c.rotate(-t * 0.72);
      c.setLineDash([18 * u, 14 * u]);
      c.strokeStyle = rgba(params.secondary, 0.55);
      c.lineWidth = 3 * u;
      c.beginPath();
      c.arc(0, 0, rad - 30 * u, 0, Math.PI * 2);
      c.stroke();
      c.setLineDash([]);
      c.restore();

      // Base track
      c.strokeStyle = 'rgba(255,255,255,0.12)';
      c.lineWidth = 18 * u;
      c.beginPath();
      c.arc(0, 0, rad, 0, Math.PI * 2);
      c.stroke();

      // Main progress arc
      const startA = -Math.PI / 2;
      const endA = startA + Math.PI * 2 * prog;
      c.save();
      c.strokeStyle = params.accent;
      c.lineWidth = 18 * u;
      c.lineCap = 'round';
      c.shadowColor = params.accent;
      c.shadowBlur = 24 * u;
      c.beginPath();
      c.arc(0, 0, rad, startA, endA);
      c.stroke();
      c.restore();

      // Leading glowing dot
      drawGlow(c, Math.cos(endA) * rad, Math.sin(endA) * rad, 34 * u, params.accent, 0.85, true);

      // Center percentage
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.font = fontSpec('mono', 78 * u, '800');
      c.fillStyle = '#f8f8f5';
      c.fillText(`${Math.round(prog * 100)}%`, 0, -10 * u);

      c.font = fontSpec('mono', 21 * u, '600');
      c.fillStyle = params.accent;
      c.fillText(params.label, 0, 52 * u);

      c.restore();
    },
  },

  // 7. 彗星光轨划过
  {
    id: 'motion.spark-trail-comet',
    track: 'code',
    category: 'motion',
    name: '彗星光轨划过',
    nameEn: 'Spark Trail Comet Path',
    description: '平滑曲线光轨 + 炽白光核与色晕尾焰 + 拖尾星屑，适合连接两个概念或点亮标题',
    tags: ['动效', '光轨', '彗星', '粒子', '科普', '透明叠层'],
    source: { type: 'adapted', origin: 'vibe-knowledge-film (MIT)', ref: 'engine/vk.js (comet / spark)' },
    defaultDuration: 2.2,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'color', label: '彗尾主色', type: 'color', default: '#f5d484' },
      { key: 'tailLength', label: '尾迹长度', type: 'number', default: 0.34, min: 0.15, max: 0.6, step: 0.02 },
      { key: 'arcHeight', label: '弧线曲度', type: 'number', default: 0.32, min: -0.6, max: 0.6, step: 0.05 },
    ],
    render({ ctx: c, width, height, p, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const e = cubicInOut(p);
      const fade = Math.sin(clamp(p) * Math.PI);

      const posAt = (k) => {
        const x0 = st.safeX * 0.6;
        const x1 = width - st.safeX * 0.6;
        const x = lerp(x0, x1, k);
        const y = st.cy - Math.sin(k * Math.PI) * height * params.arcHeight + Math.sin(k * Math.PI * 2) * 32 * u;
        return [x, y];
      };

      const steps = 42;
      const tailStart = Math.max(0, e - params.tailLength);

      c.save();
      c.globalCompositeOperation = 'lighter';
      for (let i = 0; i < steps; i++) {
        const k0 = lerp(tailStart, e, i / steps);
        const k1 = lerp(tailStart, e, (i + 1) / steps);
        const [x0, y0] = posAt(k0);
        const [x1, y1] = posAt(k1);
        const ratio = (i + 1) / steps;
        c.strokeStyle = rgba(params.color, ratio * ratio * 0.9 * (0.4 + 0.6 * fade));
        c.lineWidth = Math.max(1.5, ratio * 18 * u);
        c.lineCap = 'round';
        c.beginPath();
        c.moveTo(x0, y0);
        c.lineTo(x1, y1);
        c.stroke();
      }

      // Embers along trail
      const r = rng(99);
      for (let i = 0; i < 28; i++) {
        const k = lerp(tailStart, e, r());
        const [ex, ey] = posAt(k);
        const spread = (1 - (k - tailStart) / Math.max(0.01, e - tailStart + 0.001)) * 42 * u;
        const ox = (r() - 0.5) * spread;
        const oy = (r() - 0.5) * spread;
        const er = (1.8 + r() * 4.2) * u;
        c.fillStyle = rgba(i % 3 === 0 ? '#ffffff' : params.color, (0.25 + r() * 0.6) * fade);
        c.beginPath();
        c.arc(ex + ox, ey + oy, er, 0, Math.PI * 2);
        c.fill();
      }

      const [hx, hy] = posAt(e);
      drawGlow(c, hx, hy, 120 * u, params.color, 0.72 * (0.4 + 0.6 * fade), true);
      drawGlow(c, hx, hy, 34 * u, '#ffffff', 0.95 * (0.4 + 0.6 * fade), true);
      c.restore();
    },
  },

  // 8. 交错生长数据柱图
  {
    id: 'motion.bar-chart-grow',
    track: 'code',
    category: 'motion',
    name: '交错生长数据柱图',
    nameEn: 'Staggered Bar Chart Grow',
    description: '基于 lagged 错峰弹性生长的 5 柱数据卡 + 实时跳动顶部数值，财经与科普讲解利器',
    tags: ['动效', '柱图', '图表', '数据', '透明叠层'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/motion.js (MO.lagged)' },
    defaultDuration: 2.8,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'title', label: '图表标题', type: 'text', default: '各版本渲染吞吐 (fps)' },
      { key: 'values', label: '数值(逗号分隔)', type: 'text', default: '24, 38, 52, 68, 95' },
      { key: 'labels', label: '标签(逗号分隔)', type: 'text', default: 'v1, v2, v3, v4, Pro' },
      { key: 'accent', label: '高亮末柱色', type: 'color', default: '#e5a93c' },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitFade(t, duration, 0.25);
      if (outA <= 0.001) return;

      const vals = String(params.values || '30,50,70,90').split(',').map((s) => Math.max(1, Number(s.trim()) || 10)).slice(0, 7);
      const lbls = String(params.labels || 'A,B,C,D').split(',').map((s) => s.trim());
      const maxVal = Math.max(...vals, 1);

      const cw = Math.min(width - st.safeX * 2.2, 820 * u);
      const ch = 430 * u;
      const x0 = st.cx - cw / 2;
      const y0 = st.cy - ch / 2;

      c.save();
      c.globalAlpha = ss(t, 0, 0.22) * outA;

      c.fillStyle = 'rgba(14,17,23,0.9)';
      c.strokeStyle = 'rgba(255,255,255,0.14)';
      c.lineWidth = 2 * u;
      roundRectPath(c, x0, y0, cw, ch, 22 * u);
      c.fill();
      c.stroke();

      c.font = fontSpec('sans', 32 * u, '800');
      c.fillStyle = '#f7f3e8';
      c.textAlign = 'left';
      c.textBaseline = 'middle';
      c.fillText(params.title, x0 + 44 * u, y0 + 52 * u);

      const chartX = x0 + 52 * u;
      const chartY = y0 + 114 * u;
      const chartW = cw - 104 * u;
      const chartH = 240 * u;

      // Subtle guide lines
      c.strokeStyle = 'rgba(255,255,255,0.08)';
      c.lineWidth = 1.5 * u;
      for (let g = 0; g <= 3; g++) {
        const gy = chartY + (chartH * g) / 3;
        c.beginPath();
        c.moveTo(chartX, gy);
        c.lineTo(chartX + chartW, gy);
        c.stroke();
      }

      const n = vals.length;
      const slotW = chartW / n;
      const barW = slotW * 0.56;
      const masterP = seg(t, 0.12, 1.35);

      vals.forEach((v, i) => {
        const lp = expoOut(lagged(i, n, masterP, 0.14));
        const bh = (v / maxVal) * chartH * 0.88 * lp;
        const bx = chartX + i * slotW + (slotW - barW) / 2;
        const by = chartY + chartH - bh;
        const isLast = i === n - 1;

        c.fillStyle = isLast ? params.accent : 'rgba(204,212,224,0.38)';
        roundRectPath(c, bx, by, barW, Math.max(2, bh), 10 * u);
        c.fill();

        // Top numeric label
        c.textAlign = 'center';
        c.font = fontSpec('mono', 22 * u, '700');
        c.fillStyle = isLast ? params.accent : '#e8e5dc';
        c.fillText(formatNumber(v * lp, 0, false), bx + barW / 2, by - 18 * u);

        // Axis label
        c.font = fontSpec('mono', 21 * u, '500');
        c.fillStyle = 'rgba(220,218,210,0.72)';
        c.fillText(lbls[i] || `#${i + 1}`, bx + barW / 2, chartY + chartH + 28 * u);
      });

      c.restore();
    },
  },

  // 9. 警示摇摆脉冲角标
  {
    id: 'motion.wiggle-alert-badge',
    track: 'code',
    category: 'motion',
    name: '警示摇摆脉冲角标',
    nameEn: 'Wiggle Alert Pulse Badge',
    description: '周期轻摆 + 外扩警示脉冲环，用于提醒避坑、反常识反转或直播重要提示',
    tags: ['动效', '角标', '警示', '摇摆', '避坑', '透明叠层'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/motion.js (MO.wiggle)' },
    defaultDuration: 2.2,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'text', label: '角标文字', type: 'text', default: '注意避坑' },
      { key: 'color', label: '警示主色', type: 'color', default: '#e64935' },
      { key: 'textColor', label: '文字色', type: 'color', default: '#ffffff' },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitFade(t, duration, 0.22);
      if (outA <= 0.001) return;

      const pop = backOut(seg(t, 0, 0.34), 2.5);
      const wig = wiggle(seg(t % 1.1, 0.05, 0.58), 3) * 0.14;
      const pulse = (t * 1.4) % 1;

      c.save();
      c.translate(st.cx, st.cy);
      c.globalAlpha = outA;

      // Outer pulse halo
      const w = 360 * u;
      const h = 104 * u;
      c.strokeStyle = rgba(params.color, (1 - pulse) * 0.65);
      c.lineWidth = 4 * u;
      roundRectPath(
        c,
        -w / 2 - pulse * 52 * u,
        -h / 2 - pulse * 36 * u,
        w + pulse * 104 * u,
        h + pulse * 72 * u,
        60 * u,
      );
      c.stroke();

      c.rotate(wig);
      c.scale(pop, pop);

      c.shadowColor = rgba(params.color, 0.55);
      c.shadowBlur = 32 * u;
      c.fillStyle = params.color;
      c.strokeStyle = '#ffffff';
      c.lineWidth = 5 * u;
      roundRectPath(c, -w / 2, -h / 2, w, h, 52 * u);
      c.fill();
      c.stroke();
      c.shadowColor = 'transparent';

      // Crisp geometric exclamation triangle icon
      const ix = -w / 2 + 58 * u;
      c.fillStyle = params.textColor;
      c.beginPath();
      c.moveTo(ix, -24 * u);
      c.lineTo(ix + 24 * u, 20 * u);
      c.lineTo(ix - 24 * u, 20 * u);
      c.closePath();
      c.fill();
      c.fillStyle = params.color;
      c.fillRect(ix - 3 * u, -8 * u, 6 * u, 15 * u);
      c.beginPath();
      c.arc(ix, 13 * u, 3.2 * u, 0, Math.PI * 2);
      c.fill();

      c.font = fontSpec('sans', 42 * u, '900');
      c.fillStyle = params.textColor;
      c.textAlign = 'left';
      c.textBaseline = 'middle';
      c.fillText(params.text, -w / 2 + 104 * u, 3 * u);

      c.restore();
    },
  },

  // 10. 失焦浮尘空气粒子场
  {
    id: 'motion.floating-dust-field',
    track: 'code',
    category: 'motion',
    name: '失焦浮尘空气粒子场',
    nameEn: 'Out-of-Focus Ambient Dust',
    description: '大小不一的景深失焦光斑慢漂，为静帧和口播画面赋予电影级空气呼吸感',
    tags: ['动效', '粒子', '浮尘', '氛围', '电影感', '透明叠层'],
    source: { type: 'adapted', origin: 'vibe-knowledge-film (MIT)', ref: 'engine/vk.js (dust)' },
    defaultDuration: 4.0,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'count', label: '粒子数量', type: 'number', default: 58, min: 16, max: 140, step: 2 },
      { key: 'color', label: '光尘色调', type: 'color', default: '#f4dfad' },
      { key: 'speed', label: '漂移速度', type: 'number', default: 1.0, min: 0.2, max: 2.5, step: 0.1 },
      { key: 'size', label: '粒子大小', type: 'number', default: 1.0, min: 0.5, max: 2.0, step: 0.1 },
    ],
    render({ ctx: c, width, height, t, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      c.save();
      c.globalCompositeOperation = 'lighter';
      for (let i = 0; i < params.count; i++) {
        const big = hash(i * 3.1, 7) > 0.78;
        const r = (big ? 16 + hash(i, 41) * 26 : 3 + hash(i, 41) * 7) * u * params.size;
        const sp = (10 + hash(i, 91) * 28) * params.speed;
        const dir = hash(i, 5) * Math.PI * 2;
        const px = (((hash(i, 11) * width + Math.cos(dir) * sp * t + Math.sin(t * 0.4 + i) * 18 * u) % width) + width) % width;
        const py = (((hash(i, 23) * height + Math.sin(dir) * sp * t * 0.65 - t * 14 * params.speed) % height) + height) % height;
        const twinkle = 0.55 + 0.45 * Math.sin(t * (0.9 + hash(i, 61) * 1.4) + i * 1.7);
        const alpha = (big ? 0.18 : 0.48) * twinkle;
        drawGlow(c, px, py, r, big ? params.color : '#fff6e0', alpha, true);
      }
      c.restore();
    },
  },

  // 11. 取景框自动锁定焦点
  {
    id: 'motion.scan-frame-focus',
    track: 'code',
    category: 'motion',
    name: '取景框自动锁定焦点',
    nameEn: 'Viewfinder Autofocus Lock',
    description: '四角 L 框由松到紧对焦锁定 + 绿色确认脉冲 + 坐标读数，适合盯住画面中的关键主体',
    tags: ['动效', '取景框', '对焦', 'HUD', '摄影', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 2.2,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'tag', label: '锁定标签', type: 'text', default: 'AF-C LOCK · 50mm' },
      { key: 'seekColor', label: '搜寻框色', type: 'color', default: '#f5f2e8' },
      { key: 'lockColor', label: '锁定成功色', type: 'color', default: '#4ce08a' },
      { key: 'boxSize', label: '框体倍率', type: 'number', default: 1.0, min: 0.6, max: 1.5, step: 0.05 },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitFade(t, duration, 0.24);
      if (outA <= 0.001) return;

      const lockT = 0.72;
      const locked = t >= lockT;
      const zoomP = expoOut(seg(t, 0, lockT));
      const snap = locked ? thereAndBack(seg(t, lockT, lockT + 0.22)) * -14 * u : 0;
      const halfW = lerp(330 * u, 210 * u, zoomP) * params.boxSize + snap;
      const halfH = lerp(230 * u, 150 * u, zoomP) * params.boxSize + snap;
      const corner = 44 * u;
      const col = locked ? params.lockColor : params.seekColor;

      c.save();
      c.translate(st.cx, st.cy);
      c.globalAlpha = ss(t, 0, 0.14) * outA;

      c.strokeStyle = col;
      c.lineWidth = (locked ? 6 : 4) * u;
      c.lineCap = 'square';
      const drawCorner = (sx, sy) => {
        c.beginPath();
        c.moveTo(sx * halfW, sy * (halfH - corner));
        c.lineTo(sx * halfW, sy * halfH);
        c.lineTo(sx * (halfW - corner), sy * halfH);
        c.stroke();
      };
      drawCorner(-1, -1);
      drawCorner(1, -1);
      drawCorner(1, 1);
      drawCorner(-1, 1);

      // Center reticle crosshair
      c.lineWidth = 2.5 * u;
      c.beginPath();
      c.moveTo(-18 * u, 0); c.lineTo(18 * u, 0);
      c.moveTo(0, -18 * u); c.lineTo(0, 18 * u);
      c.stroke();

      // Label readout
      c.font = fontSpec('mono', 22 * u, '700');
      c.fillStyle = col;
      c.textAlign = 'left';
      c.textBaseline = 'bottom';
      c.fillText(locked ? `● ${params.tag}` : `◌ FOCUSING...`, -halfW, -halfH - 14 * u);

      c.font = fontSpec('mono', 18 * u, '500');
      c.textAlign = 'right';
      c.textBaseline = 'top';
      c.fillStyle = rgba(col, 0.85);
      c.fillText(`X:${Math.round(st.cx)}  Y:${Math.round(st.cy)}  T:${t.toFixed(2)}s`, halfW, halfH + 14 * u);

      c.restore();
    },
  },

  // 12. 手绘马克笔圈选划重点
  {
    id: 'motion.underline-circle-mark',
    track: 'code',
    category: 'motion',
    name: '手绘马克笔圈选划重点',
    nameEn: 'Hand-Drawn Marker Circle',
    description: '拟真不规则手绘椭圆笔触一笔绕回 + 轻微双圈回描，白板/口播视频指认核心神技',
    tags: ['动效', '手绘', '圈选', '马克笔', '白板', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 1.8,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'color', label: '马克笔色', type: 'color', default: '#e64935' },
      { key: 'lineWidth', label: '笔触粗细', type: 'number', default: 12, min: 4, max: 24, step: 1 },
      { key: 'scale', label: '圈选大小', type: 'number', default: 1.0, min: 0.5, max: 1.6, step: 0.05 },
      { key: 'seed', label: '笔触种子', type: 'number', default: 7, min: 1, max: 99, step: 1 },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitFade(t, duration, 0.25);
      if (outA <= 0.001) return;

      const drawP = cubicOut(seg(t, 0.06, 0.72));
      if (drawP <= 0) return;

      const r = rng(Math.round(params.seed) * 31 + 5);
      const rx = 250 * u * params.scale;
      const ry = 108 * u * params.scale;
      const totalAngle = Math.PI * 2.18;
      const steps = 90;
      const pts = [];
      for (let i = 0; i <= steps; i++) {
        const k = i / steps;
        const ang = -Math.PI * 0.65 + k * totalAngle;
        const wobble = Math.sin(k * 13 + r() * 0.35) * 9 * u + (k > 0.85 ? (k - 0.85) * 70 * u : 0);
        pts.push([
          st.cx + Math.cos(ang) * (rx + wobble),
          st.cy + Math.sin(ang) * (ry + wobble * 0.55) - Math.sin(ang * 2) * 8 * u,
        ]);
      }

      const maxIdx = Math.max(1, Math.floor(drawP * (pts.length - 1)));
      c.save();
      c.globalAlpha = outA;
      c.lineCap = 'round';
      c.lineJoin = 'round';

      // Soft shadow for readability on bright/busy footage
      c.strokeStyle = 'rgba(0,0,0,0.3)';
      c.lineWidth = (params.lineWidth + 4) * u;
      c.beginPath();
      c.moveTo(pts[0][0], pts[0][1] + 5 * u);
      for (let i = 1; i <= maxIdx; i++) c.lineTo(pts[i][0], pts[i][1] + 5 * u);
      c.stroke();

      // Main marker ink stroke
      c.strokeStyle = params.color;
      c.lineWidth = params.lineWidth * u;
      c.beginPath();
      c.moveTo(pts[0][0], pts[0][1]);
      for (let i = 1; i <= maxIdx; i++) c.lineTo(pts[i][0], pts[i][1]);
      c.stroke();

      // Subtle dry-brush inner highlight
      c.strokeStyle = rgba('#fff2ee', 0.38);
      c.lineWidth = Math.max(2, params.lineWidth * 0.28) * u;
      c.stroke();

      c.restore();
    },
  },

  // 13. 12fps 线条沸腾手绘轮廓
  {
    id: 'motion.line-boil',
    track: 'code',
    category: 'motion',
    name: '12fps 线条沸腾手绘轮廓',
    nameEn: 'Cel Line Boil Outline',
    description: '一拍二（12fps）切换随机种子重绘抖动轮廓，赋予静态矢量浓浓的逐帧手绘呼吸感',
    tags: ['动效', '线条沸腾', '手绘', '逐帧', '透明叠层'],
    source: { type: 'inspired', origin: 'mg-styles-15 (MIT) / anidoodle (Apache-2.0 概念启发 · 独立重写)', ref: 'demos/05-cel-boil / drawingMarks.ts' },
    defaultDuration: 3.0,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'shape', label: '图形轮廓', type: 'select', default: 'star', options: [{ label: '五角星', value: 'star' }, { label: '爱心', value: 'heart' }, { label: '右箭头', value: 'arrow' }, { label: '圆形', value: 'circle' }] },
      { key: 'strokeColor', label: '线条颜色', type: 'color', default: '#f5efe1' },
      { key: 'fillColor', label: '填色颜色', type: 'color', default: '#e5a93c' },
      { key: 'boilAmp', label: '沸腾抖动量', type: 'number', default: 5, min: 1, max: 12, step: 1 },
      { key: 'fps', label: '沸腾帧率', type: 'number', default: 12, min: 6, max: 24, step: 2 },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitFade(t, duration, 0.22);
      if (outA <= 0.001) return;

      const boilIdx = Math.floor(t * params.fps);
      const r = rng(boilIdx * 131 + 17);
      const R = 195 * u;
      const pts = [];
      if (params.shape === 'star') {
        for (let i = 0; i < 10; i++) {
          const a = -Math.PI / 2 + (i * Math.PI) / 5;
          const rad = i % 2 === 0 ? R : R * 0.44;
          pts.push([Math.cos(a) * rad, Math.sin(a) * rad]);
        }
      } else if (params.shape === 'heart') {
        for (let i = 0; i < 28; i++) {
          const a = (i / 28) * Math.PI * 2;
          const x = 16 * Math.pow(Math.sin(a), 3);
          const y = -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a));
          pts.push([x * R * 0.058, y * R * 0.058]);
        }
      } else if (params.shape === 'arrow') {
        pts.push([-R, -R * 0.34], [R * 0.14, -R * 0.34], [R * 0.14, -R * 0.68], [R, 0], [R * 0.14, R * 0.68], [R * 0.14, R * 0.34], [-R, R * 0.34]);
      } else {
        for (let i = 0; i < 24; i++) {
          const a = (i / 24) * Math.PI * 2;
          pts.push([Math.cos(a) * R * 0.85, Math.sin(a) * R * 0.85]);
        }
      }

      // Subdivide edges and jitter normals deterministically per boil frame
      const jittered = [];
      for (let i = 0; i < pts.length; i++) {
        const a = pts[i];
        const b = pts[(i + 1) % pts.length];
        const segs = 3;
        for (let s = 0; s < segs; s++) {
          const k = s / segs;
          jittered.push([
            lerp(a[0], b[0], k) + (r() - 0.5) * params.boilAmp * 2 * u,
            lerp(a[1], b[1], k) + (r() - 0.5) * params.boilAmp * 2 * u,
          ]);
        }
      }

      const pop = backOut(seg(t, 0, 0.36), 2.1);
      c.save();
      c.globalAlpha = outA;
      c.translate(st.cx, st.cy);
      c.scale(pop, pop);

      const trace = (ox, oy) => {
        c.beginPath();
        jittered.forEach(([x, y], i) => (i === 0 ? c.moveTo(x + ox, y + oy) : c.lineTo(x + ox, y + oy)));
        c.closePath();
      };

      // Slightly offset solid cel fill
      trace(6 * u, 6 * u);
      c.fillStyle = rgba(params.fillColor, 0.9);
      c.fill();

      // Double-inked boiling outline
      c.lineJoin = 'round';
      c.lineCap = 'round';
      c.strokeStyle = params.strokeColor;
      c.lineWidth = 8 * u;
      trace(0, 0);
      c.stroke();
      c.lineWidth = 3.5 * u;
      c.globalAlpha = outA * 0.65;
      trace((r() - 0.5) * 6 * u, (r() - 0.5) * 6 * u);
      c.stroke();
      c.restore();
    },
  },

  // 14. 铅笔三阶段绘制过程
  {
    id: 'motion.pencil-draw-on',
    track: 'code',
    category: 'motion',
    name: '铅笔构线→描边→排线过程',
    nameEn: 'Pencil Draw-On Construction',
    description: '模拟素描三步流程：淡辅助构线 → 清晰定稿轮廓 → 阴影斜向排线，教学感极强',
    tags: ['动效', '素描', '铅笔', '排线', '绘制过程', '透明叠层'],
    source: { type: 'inspired', origin: 'anidoodle (Apache-2.0 概念启发 · 独立重写)', ref: 'engine/src/canvas-core/drawingMarks.ts' },
    defaultDuration: 3.4,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'guideColor', label: '辅助线色', type: 'color', default: '#8aa4b8' },
      { key: 'inkColor', label: '定稿线色', type: 'color', default: '#f5efe1' },
      { key: 'shadeColor', label: '排线阴影色', type: 'color', default: '#e5a93c' },
      { key: 'scale', label: '图形大小', type: 'number', default: 1.0, min: 0.6, max: 1.4, step: 0.05 },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u * params.scale;
      const outA = exitFade(t, duration, 0.3);
      if (outA <= 0.001) return;

      const p1 = cubicOut(seg(t, 0.05, 0.95)); // construction lay-in
      const p2 = cubicOut(seg(t, 0.85, 1.9));  // crisp ink contour
      const p3 = cubicOut(seg(t, 1.75, 2.7));  // shading hatch lines
      const rad = 175 * u;

      c.save();
      c.translate(st.cx, st.cy);
      c.globalAlpha = outA;
      c.lineCap = 'round';
      c.lineJoin = 'round';

      // Stage 1: loose teacher construction guides
      if (p1 > 0) {
        c.save();
        c.strokeStyle = rgba(params.guideColor, 0.68 * (1 - p3 * 0.45));
        c.lineWidth = 2.4 * u;
        c.setLineDash([12 * u, 9 * u]);
        c.beginPath();
        c.arc(0, 0, rad * 1.12, -Math.PI * 0.6, -Math.PI * 0.6 + Math.PI * 2 * p1);
        c.stroke();
        c.setLineDash([]);
        // Cross axis lines
        const ax = rad * 1.38 * p1;
        c.beginPath();
        c.moveTo(-ax, 0); c.lineTo(ax, 0);
        c.moveTo(0, -ax); c.lineTo(0, ax);
        c.stroke();
        c.restore();
      }

      // Stage 2: final architectural bulb/lamp contour drawn along arc
      if (p2 > 0) {
        const pts = [];
        for (let i = 0; i <= 48; i++) {
          const a = -Math.PI * 0.5 + (i / 48) * Math.PI * 2;
          pts.push([Math.cos(a) * rad, Math.sin(a) * rad]);
        }
        const maxI = Math.floor(p2 * (pts.length - 1));
        c.strokeStyle = params.inkColor;
        c.lineWidth = 6 * u;
        c.beginPath();
        for (let i = 0; i <= maxI; i++) {
          i === 0 ? c.moveTo(pts[i][0], pts[i][1]) : c.lineTo(pts[i][0], pts[i][1]);
        }
        c.stroke();

        // Inner terminator ellipse
        if (p2 > 0.55) {
          const ep = seg(p2, 0.55, 1);
          c.lineWidth = 3 * u;
          c.strokeStyle = rgba(params.inkColor, 0.72);
          c.beginPath();
          c.ellipse(0, 0, rad * 0.42, rad, -0.35, -Math.PI / 2, -Math.PI / 2 + Math.PI * ep);
          c.stroke();
        }
      }

      // Stage 3: clipped diagonal shading hatch strokes on shadow crescent
      if (p3 > 0) {
        c.save();
        c.beginPath();
        c.arc(0, 0, rad - 4 * u, 0, Math.PI * 2);
        c.clip();
        const r = rng(305);
        const total = 24;
        const count = Math.ceil(total * p3);
        c.strokeStyle = rgba(params.shadeColor, 0.85);
        for (let i = 0; i < count; i++) {
          const y = -rad * 0.85 + (i / total) * rad * 1.95;
          const x0 = -rad * 0.1 + (rad * 0.45 * (y / rad)) + (r() - 0.5) * 18 * u;
          c.lineWidth = (2.2 + r() * 2.2) * u;
          c.beginPath();
          c.moveTo(x0, y + 18 * u);
          c.lineTo(x0 + rad * 0.95, y - 38 * u);
          c.stroke();
        }
        c.restore();
      }
      c.restore();
    },
  },

  // 15. 蜡笔来回涂抹填充
  {
    id: 'motion.scribble-fill',
    track: 'code',
    category: 'motion',
    name: '蜡笔来回涂抹填充',
    nameEn: 'Wax Crayon Scribble Fill',
    description: '锯齿折返蜡笔笔触在图形内部渐进铺满，保留手工纸面漏白肌理与粗轮廓',
    tags: ['动效', '蜡笔', '涂鸦', '童趣', '手绘', '透明叠层'],
    source: { type: 'inspired', origin: 'anidoodle (Apache-2.0 概念启发 · 独立重写)', ref: 'engine/src/canvas-core/balloon.ts' },
    defaultDuration: 2.6,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'color', label: '蜡笔颜色', type: 'color', default: '#f4a261' },
      { key: 'outlineColor', label: '轮廓颜色', type: 'color', default: '#2b2420' },
      { key: 'density', label: '笔触密度', type: 'number', default: 24, min: 12, max: 38, step: 2 },
      { key: 'strokeW', label: '笔触粗细', type: 'number', default: 18, min: 8, max: 28, step: 2 },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitFade(t, duration, 0.25);
      if (outA <= 0.001) return;

      const fillP = cubicInOut(seg(t, 0.08, 1.55));
      const rx = 255 * u;
      const ry = 175 * u;
      const r = rng(608);

      c.save();
      c.translate(st.cx, st.cy);
      c.globalAlpha = outA;

      // Clip zigzag crayon strokes inside organic rounded badge
      c.save();
      roundRectPath(c, -rx, -ry, rx * 2, ry * 2, 72 * u);
      c.clip();

      const lines = Math.round(params.density);
      const maxL = fillP * lines;
      c.lineCap = 'round';
      c.lineJoin = 'round';
      c.strokeStyle = params.color;
      c.lineWidth = params.strokeW * u;
      c.beginPath();
      for (let i = 0; i <= Math.floor(maxL); i++) {
        const y = -ry - 16 * u + (i / lines) * (ry * 2 + 32 * u);
        const x = (i % 2 === 0 ? -rx - 22 * u : rx + 22 * u) + (r() - 0.5) * 18 * u;
        if (i === 0) c.moveTo(x, y);
        else c.lineTo(x, y + (r() - 0.5) * 10 * u);
      }
      c.globalAlpha = outA * 0.88;
      c.stroke();

      // Secondary lighter wax burnish pass for tooth texture
      c.strokeStyle = '#fff5dc';
      c.lineWidth = Math.max(2, params.strokeW * 0.36) * u;
      c.globalAlpha = outA * 0.26 * fillP;
      c.stroke();
      c.restore();

      // Double hand-drawn crayon contour
      c.strokeStyle = params.outlineColor;
      c.lineWidth = 8 * u;
      roundRectPath(c, -rx, -ry, rx * 2, ry * 2, 72 * u);
      c.stroke();
      c.strokeStyle = '#ffffff';
      c.lineWidth = 3 * u;
      c.globalAlpha = outA * 0.48;
      roundRectPath(c, -rx + 4 * u, -ry + 4 * u, rx * 2 - 8 * u, ry * 2 - 8 * u, 68 * u);
      c.stroke();
      c.restore();
    },
  },

  // 16. 液态融球 Metaball 动效
  {
    id: 'motion.liquid-blobs',
    track: 'code',
    category: 'motion',
    name: '液态融球 Metaball 动效',
    nameEn: 'Liquid Metaball Cluster',
    description: '离屏径向渐变 alpha 叠加阈值提取有机流体融合轮廓，丝滑高质感的品牌背景主元素',
    tags: ['动效', '液态', 'Metaball', '融合', '流体', '透明叠层'],
    source: { type: 'adapted', origin: 'mg-styles-15 (MIT)', ref: 'demos/07-liquid' },
    defaultDuration: 4.0,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'colorA', label: '流体主色', type: 'color', default: '#e5a93c' },
      { key: 'colorB', label: '流体副色', type: 'color', default: '#2ec4b6' },
      { key: 'blobCount', label: '液球数量', type: 'number', default: 5, min: 3, max: 8, step: 1 },
      { key: 'speed', label: '流动速度', type: 'number', default: 1.0, min: 0.3, max: 2.2, step: 0.1 },
    ],
    render({ ctx: c, width: W, height: H, t, params }) {
      // Compute metaball alpha field at compact resolution for smooth 60fps performance
      const gw = Math.max(120, Math.round(W / 6));
      const gh = Math.max(120, Math.round(H / 6));
      const field = scratch('meta_field', gw, gh);
      const fg = field.getContext('2d');
      fg.clearRect(0, 0, gw, gh);

      const minS = Math.min(gw, gh);
      const blobs = [];
      for (let i = 0; i < params.blobCount; i++) {
        const ang = (i / params.blobCount) * Math.PI * 2 + t * 0.75 * params.speed * (i % 2 === 0 ? 1 : -0.7);
        const orbit = minS * (0.14 + 0.12 * Math.sin(t * 1.1 + i * 1.9));
        blobs.push({
          x: gw / 2 + Math.cos(ang) * orbit,
          y: gh / 2 + Math.sin(ang * 1.15) * orbit * 0.72,
          r: minS * (0.24 + 0.05 * Math.sin(t * 1.6 + i)),
        });
      }

      blobs.forEach((b) => {
        const g = fg.createRadialGradient(b.x, b.y, 0, b.x, b.y, b.r);
        g.addColorStop(0, 'rgba(255,255,255,1)');
        g.addColorStop(0.55, 'rgba(255,255,255,0.48)');
        g.addColorStop(1, 'rgba(255,255,255,0)');
        fg.fillStyle = g;
        fg.beginPath();
        fg.arc(b.x, b.y, b.r, 0, Math.PI * 2);
        fg.fill();
      });

      const img = fg.getImageData(0, 0, gw, gh);
      const d = img.data;
      const [r1, g1, b1] = hex(params.colorA);
      const [r2, g2, b2] = hex(params.colorB);

      for (let y = 0; y < gh; y++) {
        for (let x = 0; x < gw; x++) {
          const i = (y * gw + x) * 4;
          const a = d[i + 3];
          if (a < 138) {
            d[i + 3] = 0;
            continue;
          }
          const k = clamp((x / gw) * 0.8 + (y / gh) * 0.2);
          const rim = a < 168 ? 1.16 : 1.0;
          d[i] = Math.min(255, Math.round(lerp(r1, r2, k) * rim));
          d[i + 1] = Math.min(255, Math.round(lerp(g1, g2, k) * rim));
          d[i + 2] = Math.min(255, Math.round(lerp(b1, b2, k) * rim));
          d[i + 3] = Math.min(255, Math.round(clamp((a - 138) / 22) * 245));
        }
      }
      fg.putImageData(img, 0, 0);

      c.save();
      c.imageSmoothingEnabled = true;
      c.imageSmoothingQuality = 'high';
      c.drawImage(field, 0, 0, W, H);
      c.restore();
    },
  },

  // 17. 多边形丝滑形变动画
  {
    id: 'motion.shape-morph',
    track: 'code',
    category: 'motion',
    name: '多边形丝滑形变动画',
    nameEn: 'Smooth Polygon Morph Loop',
    description: '等距重采样顶点实现 圆 → 圆角方 → 六芒星 无缝连续形变，极简高级品牌徽标演绎',
    tags: ['动效', '形变', 'Morph', '几何', '循环', '透明叠层'],
    source: { type: 'inspired', origin: 'mg-styles-15 (MIT) / anidoodle (Apache-2.0 概念启发 · 独立重写)', ref: 'demos/08-morph / morph.ts' },
    defaultDuration: 3.6,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'color', label: '主图形色', type: 'color', default: '#e5a93c' },
      { key: 'strokeColor', label: '外描边色', type: 'color', default: '#f5efe1' },
      { key: 'scale', label: '图形缩放', type: 'number', default: 1.0, min: 0.6, max: 1.4, step: 0.05 },
    ],
    render({ ctx: c, width, height, p, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u * params.scale;
      const N = 72;
      const R = 190 * u;

      const circlePts = Array.from({ length: N }, (_, i) => {
        const a = (i / N) * Math.PI * 2 - Math.PI / 2;
        return [Math.cos(a) * R, Math.sin(a) * R];
      });
      const squarePts = Array.from({ length: N }, (_, i) => {
        const a = (i / N) * Math.PI * 2 - Math.PI / 2;
        const cs = Math.cos(a);
        const sn = Math.sin(a);
        const d = Math.pow(Math.pow(Math.abs(cs), 4) + Math.pow(Math.abs(sn), 4), 0.25);
        return [(cs / d) * R * 0.94, (sn / d) * R * 0.94];
      });
      const starPts = Array.from({ length: N }, (_, i) => {
        const a = (i / N) * Math.PI * 2 - Math.PI / 2;
        const rad = R * (0.72 + 0.34 * Math.cos(6 * a));
        return [Math.cos(a) * rad, Math.sin(a) * rad];
      });

      const shapes = [circlePts, squarePts, starPts, circlePts];
      const segIdx = Math.min(2, Math.floor(p * 3));
      const localP = cubicInOut((p * 3) - segIdx);
      const A = shapes[segIdx];
      const B = shapes[segIdx + 1];

      c.save();
      c.translate(st.cx, st.cy);
      c.rotate(p * Math.PI * 0.5);

      c.beginPath();
      for (let i = 0; i < N; i++) {
        const x = lerp(A[i][0], B[i][0], localP);
        const y = lerp(A[i][1], B[i][1], localP);
        i === 0 ? c.moveTo(x, y) : c.lineTo(x, y);
      }
      c.closePath();

      c.shadowColor = rgba(params.color, 0.35);
      c.shadowBlur = 32 * u;
      c.fillStyle = params.color;
      c.fill();
      c.shadowBlur = 0;
      c.strokeStyle = params.strokeColor;
      c.lineWidth = 6 * u;
      c.stroke();

      // Subtle inner tracking dot
      c.fillStyle = '#14161b';
      c.beginPath();
      c.arc(0, 0, 18 * u, 0, Math.PI * 2);
      c.fill();
      c.restore();
    },
  },

  // 18. 包豪斯原色几何构成
  {
    id: 'motion.bauhaus-shapes',
    track: 'code',
    category: 'motion',
    name: '包豪斯原色几何构成',
    nameEn: 'Bauhaus Constructivist Grid',
    description: '红/黄/深蓝三原色圆、方、半圆沿严格网格错峰滑入旋转构成海报级几何画面',
    tags: ['动效', '包豪斯', '几何', '海报', '构成主义', '透明叠层'],
    source: { type: 'inspired', origin: 'mg-styles-15 (MIT) / lemo-opuscar (MIT 代码概念启发 · 独立重写)', ref: 'demos/09-bauhaus' },
    defaultDuration: 2.8,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'red', label: '原色红', type: 'color', default: '#d1362a' },
      { key: 'yellow', label: '原色黄', type: 'color', default: '#f2b705' },
      { key: 'blue', label: '原色蓝', type: 'color', default: '#1f4e79' },
      { key: 'ink', label: '黑线条色', type: 'color', default: '#14161a' },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitFade(t, duration, 0.25);
      if (outA <= 0.001) return;

      const S = 180 * u;
      c.save();
      c.translate(st.cx, st.cy);
      c.globalAlpha = outA;

      const p1 = expoOut(seg(t, 0.0, 0.6));
      const p2 = expoOut(seg(t, 0.16, 0.78));
      const p3 = expoOut(seg(t, 0.32, 0.94));
      const p4 = expoOut(seg(t, 0.46, 1.06));

      // Top-left blue square
      c.save();
      c.translate(lerp(-S * 2.5, -S * 0.55, p1), -S * 0.55);
      c.rotate((1 - p1) * -0.4);
      c.fillStyle = params.blue;
      c.fillRect(-S * 0.5, -S * 0.5, S, S);
      c.restore();

      // Top-right yellow quarter circle
      c.save();
      c.translate(S * 0.55, lerp(-S * 2.2, -S * 0.55, p2));
      c.fillStyle = params.yellow;
      c.beginPath();
      c.moveTo(-S * 0.5, S * 0.5);
      c.arc(-S * 0.5, S * 0.5, S, -Math.PI / 2, 0);
      c.closePath();
      c.fill();
      c.restore();

      // Bottom-left crimson semicircle
      c.save();
      c.translate(-S * 0.55, lerp(S * 2.2, S * 0.55, p3));
      c.fillStyle = params.red;
      c.beginPath();
      c.arc(0, -S * 0.5, S * 0.5, 0, Math.PI);
      c.closePath();
      c.fill();
      c.restore();

      // Bottom-right black circle + cross dot
      c.save();
      c.translate(lerp(S * 2.5, S * 0.55, p4), S * 0.55);
      c.scale(p4, p4);
      c.fillStyle = params.ink;
      c.beginPath();
      c.arc(0, 0, S * 0.48, 0, Math.PI * 2);
      c.fill();
      c.fillStyle = params.yellow;
      c.beginPath();
      c.arc(0, 0, S * 0.16, 0, Math.PI * 2);
      c.fill();
      c.restore();

      // Crisp diagonal accent ruler
      const lp = expoOut(seg(t, 0.58, 1.1));
      c.strokeStyle = '#f5efe1';
      c.lineWidth = 6 * u;
      c.beginPath();
      c.moveTo(-S * 1.15, S * 1.05);
      c.lineTo(lerp(-S * 1.15, S * 1.15, lp), lerp(S * 1.05, -S * 1.05, lp));
      c.stroke();
      c.restore();
    },
  },

  // 19. 等轴 2.5D 方块阵列生长
  {
    id: 'motion.isometric-build',
    track: 'code',
    category: 'motion',
    name: '等轴 2.5D 方块阵列生长',
    nameEn: 'Isometric 2.5D Cube Build',
    description: '4×4 等距立体方块按错峰节奏依次顶起拔高，三面精准受光着色，科技与城市科普绝佳',
    tags: ['动效', '等轴', '2.5D', '方块', '立体', '透明叠层'],
    source: { type: 'adapted', origin: 'mg-styles-15 (MIT)', ref: 'demos/03-isometric' },
    defaultDuration: 2.8,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'topColor', label: '顶面高光色', type: 'color', default: '#f4c542' },
      { key: 'leftColor', label: '左侧中调色', type: 'color', default: '#2ec4b6' },
      { key: 'rightColor', label: '右侧暗面色', type: 'color', default: '#1a5e63' },
      { key: 'grid', label: '阵列边长', type: 'number', default: 4, min: 3, max: 5, step: 1 },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitFade(t, duration, 0.25);
      if (outA <= 0.001) return;

      const N = Math.round(params.grid);
      const tileW = (76 * u) * (4 / N);
      const tileH = tileW * 0.5;
      const maxH = 195 * u;
      const masterP = seg(t, 0.06, 1.45);

      const drawCube = (ix, iy, h) => {
        const sx = (ix - iy) * tileW;
        const sy = (ix + iy) * tileH - (N - 1) * tileH + 90 * u;
        // Top face
        c.fillStyle = params.topColor;
        c.beginPath();
        c.moveTo(sx, sy - h - tileH);
        c.lineTo(sx + tileW, sy - h);
        c.lineTo(sx, sy - h + tileH);
        c.lineTo(sx - tileW, sy - h);
        c.closePath();
        c.fill();
        // Left face
        c.fillStyle = params.leftColor;
        c.beginPath();
        c.moveTo(sx - tileW, sy - h);
        c.lineTo(sx, sy - h + tileH);
        c.lineTo(sx, sy + tileH);
        c.lineTo(sx - tileW, sy);
        c.closePath();
        c.fill();
        // Right face
        c.fillStyle = params.rightColor;
        c.beginPath();
        c.moveTo(sx + tileW, sy - h);
        c.lineTo(sx, sy - h + tileH);
        c.lineTo(sx, sy + tileH);
        c.lineTo(sx + tileW, sy);
        c.closePath();
        c.fill();
      };

      c.save();
      c.translate(st.cx, st.cy);
      c.globalAlpha = outA;

      for (let ix = 0; ix < N; ix++) {
        for (let iy = 0; iy < N; iy++) {
          const idx = ix * N + iy;
          const lp = backOut(lagged(idx, N * N, masterP, 0.06), 1.4);
          const heightFactor = 0.25 + 0.75 * hash(ix * 13 + iy * 7, 29);
          const breathe = 1 + 0.08 * Math.sin(t * 2.5 + ix + iy);
          const h = Math.max(8 * u, maxH * heightFactor * lp * breathe);
          drawCube(ix, iy, h);
        }
      }
      c.restore();
    },
  },
];
