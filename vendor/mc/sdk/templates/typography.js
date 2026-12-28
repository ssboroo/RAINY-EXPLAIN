/**
 * erDuo-MotionCraft (MotionCraft Templates) — Typography (17 executable templates, prefix: typo.*).
 * Copyright (c) 2026 耳朵Kerber — MIT License.
 * Contains original and independently re-implemented Canvas2D templates referencing ideas from
 * huashu-art-motion (MIT), vibe-knowledge-film (MIT), mg-styles-15 (MIT), anidoodle (Apache-2.0, modified/rewritten),
 * and lemo-opuscar (MIT code ideas only). See THIRD_PARTY_NOTICES.md and LICENSES/.
 * All templates natively support transparent alpha export and 16:9 / 9:16 / 1:1 scaling.
 */

import { clamp, lerp, seg, ss, rgba, hex, mix, rng, hash, formatNumber } from '../core/math.js';
import { expoOut, cubicOut, cubicInOut, backOut, elasticOut, springHz, slamK, step, at } from '../core/easing.js';
import { resolveStage, fontSpec } from '../core/stage.js';
import {
  fitText, drawTrackedText, drawTabularText, roundRectPath, drawGlow, scratch,
} from '../core/canvas.js';

function exitAlpha(t, duration, fadeOut = 0.24) {
  if (fadeOut <= 0) return 1;
  return 1 - ss(t, Math.max(0, duration - fadeOut), duration);
}

export const TYPOGRAPHY_TEMPLATES = [
  // 1. 重音砸入大字
  {
    id: 'typo.kinetic-slam',
    track: 'code',
    category: 'typography',
    name: '重音砸入大字',
    nameEn: 'Kinetic Slam Impact Title',
    description: '高能弹性过冲砸落 + 冲击波扩散环 + 副标题升起，适合开场钩子、反转与关键金句',
    tags: ['花字', '重音', '砸入', '开场钩子', '透明叠层'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/typo.js (TY.slam)' },
    defaultDuration: 2.4,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'text', label: '主标题', type: 'text', default: '别再做 PPT 视频' },
      { key: 'subtext', label: '副标题', type: 'text', default: '一帧砸出视觉重音' },
      { key: 'color', label: '主字色', type: 'color', default: '#f7f3e8' },
      { key: 'accent', label: '强调色', type: 'color', default: '#e5a93c' },
      { key: 'size', label: '字号倍率', type: 'number', default: 1.0, min: 0.6, max: 1.5, step: 0.05 },
      { key: 'shockwave', label: '冲击环', type: 'boolean', default: true },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitAlpha(t, duration, 0.26);
      if (outA <= 0.001) return;

      const hitT = 0.08;
      const lt = t - hitT;
      const k = lt <= 0 ? 0 : springHz(lt, 2.35, 9.5);
      const sc = lt <= 0 ? 1.85 : lerp(1.85, 1, k);
      const inA = clamp(lt / 0.07);
      const shakeT = lt > 0.03 && lt < 0.22 ? (lt - 0.03) / 0.19 : 1;
      const shakeY = shakeT < 1 ? Math.sin(shakeT * Math.PI * 5) * (1 - shakeT) * 14 * u : 0;

      // Shockwave ring on impact
      if (params.shockwave && lt > 0.02 && lt < 0.85) {
        const sp = expoOut(seg(lt, 0.02, 0.85));
        const r = lerp(80 * u, 520 * u, sp);
        c.save();
        c.globalAlpha = (1 - sp) * 0.65 * outA;
        c.strokeStyle = params.accent;
        c.lineWidth = Math.max(1.5, 14 * u * (1 - sp));
        c.beginPath();
        c.ellipse(st.cx, st.cy - 20 * u, r, r * 0.42, 0, 0, Math.PI * 2);
        c.stroke();

        // Radial spark ticks
        const rr = rng(71);
        for (let i = 0; i < 12; i++) {
          const ang = (i / 12) * Math.PI * 2 + (rr() - 0.5) * 0.22;
          const r0 = r * 0.78;
          const r1 = r * (0.94 + rr() * 0.18);
          c.lineWidth = Math.max(1.5, 4 * u * (1 - sp));
          c.beginPath();
          c.moveTo(st.cx + Math.cos(ang) * r0, st.cy - 20 * u + Math.sin(ang) * r0 * 0.48);
          c.lineTo(st.cx + Math.cos(ang) * r1, st.cy - 20 * u + Math.sin(ang) * r1 * 0.48);
          c.stroke();
        }
        c.restore();
      }

      // Main headline
      const maxW = width - st.safeX * 2.2;
      const baseSize = (st.isPortrait ? 124 : 138) * u * params.size;
      const fit = fitText(c, params.text, maxW, baseSize, 'sans', { weight: '900', maxLines: 2 });
      const lineH = fit.size * 1.14;
      const blockTop = st.cy - ((fit.lines.length - 1) * lineH) / 2 - 24 * u;

      c.save();
      c.globalAlpha = inA * outA;
      c.translate(st.cx, st.cy - 24 * u + shakeY);
      c.scale(sc, sc);
      c.translate(-st.cx, -(st.cy - 24 * u));

      // Underline accent bar sweeping in
      const barP = expoOut(seg(lt, 0.16, 0.55));
      if (barP > 0) {
        const bw = Math.min(maxW * 0.72, fit.size * 4.4) * barP;
        const by = blockTop + (fit.lines.length - 1) * lineH + fit.size * 0.56;
        c.fillStyle = params.accent;
        roundRectPath(c, st.cx - bw / 2, by, bw, 12 * u, 6 * u);
        c.fill();
      }

      fit.lines.forEach((line, i) => {
        const ly = blockTop + i * lineH;
        c.font = fit.font;
        c.textAlign = 'center';
        c.textBaseline = 'middle';
        c.shadowColor = 'rgba(0,0,0,0.62)';
        c.shadowOffsetY = 12 * u;
        c.shadowBlur = 28 * u;
        c.lineJoin = 'round';
        c.strokeStyle = 'rgba(12,14,18,0.88)';
        c.lineWidth = Math.max(4, fit.size * 0.12);
        c.strokeText(line, st.cx, ly);
        c.shadowColor = 'transparent';
        c.fillStyle = params.color;
        c.fillText(line, st.cx, ly);
      });
      c.restore();

      // Subtitle rise
      const subP = expoOut(seg(t, 0.36, 0.78));
      if (params.subtext && subP > 0) {
        const subY = blockTop + (fit.lines.length - 1) * lineH + fit.size * 1.1;
        const subFont = fontSpec('sans', 36 * u * params.size, '600');
        c.save();
        c.globalAlpha = subP * outA;
        c.beginPath();
        c.rect(0, subY - 34 * u, width, 68 * u);
        c.clip();
        drawTrackedText(c, params.subtext, st.cx, subY + (1 - subP) * 44 * u, {
          font: subFont,
          fill: params.accent,
          track: 4 * u,
          align: 'center',
        });
        c.restore();
      }
    },
  },

  // 2. 荧光笔划过强调
  {
    id: 'typo.highlighter-reveal',
    track: 'code',
    category: 'typography',
    name: '荧光笔划过强调',
    nameEn: 'Highlighter Marker Keyword',
    description: '斜切荧光马克笔刷出背景色块，配合关键词弹跳放大钉住，适合科普划重点',
    tags: ['花字', '荧光笔', '科普', '重点强调', '透明叠层'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/typo.js (TY.marker / TY.keyword)' },
    defaultDuration: 2.8,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'prefix', label: '引导短语', type: 'text', default: '记住这条规则：' },
      { key: 'keyword', label: '强调关键词', type: 'text', default: '光比决定情绪' },
      { key: 'markerColor', label: '荧光笔色', type: 'color', default: '#f4c542' },
      { key: 'textColor', label: '文字颜色', type: 'color', default: '#f5f2ea' },
      { key: 'inkColor', label: '高亮字色', type: 'color', default: '#111317' },
      { key: 'skew', label: '斜切角度', type: 'number', default: 0.18, min: 0, max: 0.35, step: 0.02 },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitAlpha(t, duration, 0.25);
      if (outA <= 0.001) return;

      c.save();
      c.globalAlpha = outA;

      const maxW = width - st.safeX * 2.4;
      const preP = expoOut(seg(t, 0.08, 0.5));
      if (params.prefix && preP > 0) {
        const pf = fontSpec('sans', 40 * u, '600');
        c.save();
        c.globalAlpha = preP * outA;
        drawTrackedText(c, params.prefix, st.cx, st.cy - 92 * u + (1 - preP) * 24 * u, {
          font: pf,
          fill: params.textColor,
          stroke: 'rgba(10,12,15,0.6)',
          strokeW: 4 * u,
          track: 2 * u,
        });
        c.restore();
      }

      const fit = fitText(c, params.keyword, maxW * 0.88, (st.isPortrait ? 96 : 112) * u, 'sans', { weight: '900', maxLines: 1 });
      c.font = fit.font;
      const tw = c.measureText(fit.lines[0]).width;
      const padX = 42 * u;
      const bh = fit.size * 1.48;
      const bx = st.cx - tw / 2 - padX;
      const by = st.cy - bh / 2 + 12 * u;
      const totalW = tw + padX * 2;

      const markerP = expoOut(seg(t, 0.42, 0.86));
      const hitScale = t < 0.86 ? 1 : lerp(1, 1.09, springHz(t - 0.86, 2.6, 8));

      c.save();
      c.translate(st.cx, st.cy + 12 * u);
      c.scale(hitScale, hitScale);
      c.translate(-st.cx, -(st.cy + 12 * u));

      // Hand-brushed marker block
      if (markerP > 0) {
        const mw = totalW * markerP;
        const sk = bh * params.skew;
        c.save();
        c.shadowColor = 'rgba(0,0,0,0.35)';
        c.shadowBlur = 22 * u;
        c.shadowOffsetY = 8 * u;
        c.fillStyle = params.markerColor;
        c.beginPath();
        c.moveTo(bx + sk, by);
        c.lineTo(bx + mw + sk, by - 3 * u);
        c.lineTo(bx + mw, by + bh);
        c.lineTo(bx, by + bh + 2 * u);
        c.closePath();
        c.fill();
        c.restore();

        // Subtle second brush streak
        c.save();
        c.globalAlpha = 0.25 * outA;
        c.fillStyle = '#ffffff';
        c.beginPath();
        c.moveTo(bx + sk + 12 * u, by + 10 * u);
        c.lineTo(bx + mw * 0.92 + sk, by + 10 * u);
        c.lineTo(bx + mw * 0.92, by + 26 * u);
        c.lineTo(bx + 12 * u, by + 26 * u);
        c.closePath();
        c.fill();
        c.restore();
      }

      // Main keyword rising inside clipped slot
      const wordP = expoOut(seg(t, 0.22, 0.62));
      if (wordP > 0) {
        const colMix = seg(t, 0.48, 0.68);
        const textCol = colMix > 0.5 ? params.inkColor : params.textColor;
        c.save();
        c.beginPath();
        c.rect(bx - 24 * u, by - 14 * u, totalW + 64 * u, bh + 28 * u);
        c.clip();
        c.font = fit.font;
        c.textAlign = 'center';
        c.textBaseline = 'middle';
        c.fillStyle = textCol;
        c.fillText(fit.lines[0], st.cx, st.cy + 14 * u + (1 - wordP) * bh * 0.85);
        c.restore();
      }

      // Hand-drawn underline accent beneath marker
      const ulP = expoOut(seg(t, 0.92, 1.32));
      if (ulP > 0) {
        c.strokeStyle = params.markerColor;
        c.lineWidth = 5 * u;
        c.lineCap = 'round';
        c.beginPath();
        c.moveTo(bx + 8 * u, by + bh + 18 * u);
        c.lineTo(bx + 8 * u + (totalW - 16 * u) * ulP, by + bh + 14 * u);
        c.stroke();
      }

      c.restore();
      c.restore();
    },
  },

  // 3. 鎏金渐显片名卡
  {
    id: 'typo.gilt-cinematic',
    track: 'code',
    category: 'typography',
    name: '鎏金渐显片名卡',
    nameEn: 'Gilt Cinematic Title Card',
    description: '逐字失焦显影 + 金属竖向渐变 + 上下鎏金细线展开，适配人文/历史/无旁白知识短片',
    tags: ['花字', '片名', '鎏金', '电影感', '透明叠层'],
    source: { type: 'adapted', origin: 'vibe-knowledge-film (MIT)', ref: 'engine/vk-kit.js (gilt)' },
    defaultDuration: 3.4,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'title', label: '主片名', type: 'text', default: '光影的秩序' },
      { key: 'subtitle', label: '英文/副标题', type: 'text', default: 'THE ARCHITECTURE OF LIGHT' },
      { key: 'chapter', label: '章节序号', type: 'text', default: 'PROLOGUE · 序幕' },
      { key: 'goldHi', label: '高光金色', type: 'color', default: '#f4e0b7' },
      { key: 'goldLo', label: '暗部金色', type: 'color', default: '#b98a3e' },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitAlpha(t, duration, 0.5);
      if (outA <= 0.001) return;

      c.save();
      c.globalAlpha = outA;

      const maxW = width - st.safeX * 2.5;
      const chP = ss(t, 0.08, 0.65);
      if (params.chapter && chP > 0) {
        c.save();
        c.globalAlpha = chP * 0.85 * outA;
        drawTrackedText(c, params.chapter, st.cx, st.cy - 135 * u, {
          font: fontSpec('mono', 22 * u, '500'),
          fill: params.goldHi,
          track: 8 * u,
        });
        c.restore();
      }

      // Thin ornamental rules
      const ruleP = expoOut(seg(t, 0.18, 1.15));
      const ruleW = Math.min(maxW * 0.72, 680 * u) * ruleP;
      const gradRule = c.createLinearGradient(st.cx - ruleW / 2, 0, st.cx + ruleW / 2, 0);
      gradRule.addColorStop(0, rgba(params.goldLo, 0));
      gradRule.addColorStop(0.5, rgba(params.goldHi, 0.9));
      gradRule.addColorStop(1, rgba(params.goldLo, 0));
      c.strokeStyle = gradRule;
      c.lineWidth = Math.max(1, 2 * u);
      c.beginPath();
      c.moveTo(st.cx - ruleW / 2, st.cy - 92 * u);
      c.lineTo(st.cx + ruleW / 2, st.cy - 92 * u);
      c.moveTo(st.cx - ruleW / 2, st.cy + 74 * u);
      c.lineTo(st.cx + ruleW / 2, st.cy + 74 * u);
      c.stroke();

      // Central diamond ornament
      if (ruleP > 0.2) {
        c.fillStyle = params.goldHi;
        c.save();
        c.translate(st.cx, st.cy - 92 * u);
        c.rotate(Math.PI / 4);
        const ds = 6 * u * ruleP;
        c.fillRect(-ds, -ds, ds * 2, ds * 2);
        c.restore();
      }

      // Character-by-character blur-to-sharp reveal
      const chars = Array.from(params.title || '');
      const baseSize = (st.isPortrait ? 102 : 118) * u;
      const track = 20 * u;
      const fit = fitText(c, params.title, maxW * 0.85, baseSize, 'serif', { weight: '700', maxLines: 1 });
      const size = fit.size;
      const font = fontSpec('serif', size, '700');
      c.font = font;
      const ws = chars.map((ch) => c.measureText(ch).width);
      const totalW = ws.reduce((a, b) => a + b, 0) + Math.max(0, chars.length - 1) * track * (size / baseSize);
      const scaledTrack = totalW > maxW ? track * 0.35 : track * (size / baseSize);
      const finalW = ws.reduce((a, b) => a + b, 0) + Math.max(0, chars.length - 1) * scaledTrack;
      let cx = st.cx - finalW / 2;

      const textGrad = c.createLinearGradient(0, st.cy - size * 0.56, 0, st.cy + size * 0.44);
      textGrad.addColorStop(0, params.goldHi);
      textGrad.addColorStop(0.52, '#f9f1de');
      textGrad.addColorStop(1, params.goldLo);

      drawGlow(c, st.cx, st.cy - 8 * u, 360 * u, params.goldLo, 0.16 * ss(t, 0.4, 1.4), true);

      chars.forEach((ch, i) => {
        const p = ss(t, 0.25 + i * 0.12, 0.95 + i * 0.12);
        if (p > 0.005) {
          c.save();
          c.globalAlpha = p * outA;
          const blurPx = (1 - p) * 14 * u;
          if (blurPx > 0.4) c.filter = `blur(${blurPx.toFixed(1)}px)`;
          c.font = font;
          c.textAlign = 'left';
          c.textBaseline = 'middle';
          c.shadowColor = rgba(params.goldLo, 0.55);
          c.shadowBlur = 22 * u;
          c.fillStyle = textGrad;
          c.fillText(ch, cx, st.cy - 8 * u + (1 - p) * 20 * u);
          c.restore();
        }
        cx += ws[i] + scaledTrack;
      });

      // Subtitle
      const subP = ss(t, 0.85, 1.65);
      if (params.subtitle && subP > 0) {
        c.save();
        c.globalAlpha = subP * 0.82 * outA;
        drawTrackedText(c, params.subtitle, st.cx, st.cy + 114 * u + (1 - subP) * 10 * u, {
          font: fontSpec('serif', 24 * u, '400'),
          fill: '#e8e0cf',
          track: 7 * u,
        });
        c.restore();
      }

      c.restore();
    },
  },

  // 4. 综艺爆款描边贴纸花字
  {
    id: 'typo.variety-pop-sticker',
    track: 'code',
    category: 'typography',
    name: '综艺爆款描边贴纸花字',
    nameEn: 'Variety Pop Sticker Title',
    description: '三层粗描边 + 立体硬投影 + Q 弹果冻弹入 + 贴纸微倾，爆款短视频强调神技',
    tags: ['花字', '综艺', '描边', '贴纸', '弹入', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 2.5,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'text', label: '主花字', type: 'text', default: '绝了！太丝滑' },
      { key: 'tag', label: '顶部角标', type: 'text', default: '重点来了' },
      { key: 'fillColor', label: '字面主色', type: 'color', default: '#ffe14d' },
      { key: 'strokeOuter', label: '外描边色', type: 'color', default: '#16171d' },
      { key: 'badgeColor', label: '角标底色', type: 'color', default: '#e64935' },
      { key: 'tilt', label: '倾斜角度', type: 'number', default: -4, min: -12, max: 12, step: 1 },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outP = ss(t, Math.max(0, duration - 0.22), duration);
      const outScale = 1 - outP * 0.25;
      const outA = 1 - outP;
      if (outA <= 0.001) return;

      const inP = seg(t, 0, 0.42);
      const bounce = inP >= 1 ? 1 : backOut(inP, 2.7);
      const squashX = inP < 0.25 ? lerp(0.55, 1.15, inP / 0.25) : lerp(1.15, 1, cubicOut(seg(inP, 0.25, 0.65)));
      const squashY = inP < 0.25 ? lerp(0.45, 0.9, inP / 0.25) : lerp(0.9, 1, cubicOut(seg(inP, 0.25, 0.65)));
      const tiltRad = (params.tilt * Math.PI) / 180;
      const wobble = Math.sin(t * 5.2) * 0.015 * ss(t, 0.45, 0.8);

      const maxW = width - st.safeX * 2.1;
      const baseSize = (st.isPortrait ? 128 : 148) * u;
      const fit = fitText(c, params.text, maxW, baseSize, 'sans', { weight: '900', maxLines: 2 });
      const lineH = fit.size * 1.18;

      c.save();
      c.globalAlpha = outA * clamp(t / 0.06);
      c.translate(st.cx, st.cy + 10 * u);
      c.rotate(tiltRad + wobble);
      c.scale(bounce * squashX * outScale, bounce * squashY * outScale);

      // Little comic pop sparkles around sticker
      const sparkP = ss(t, 0.14, 0.52);
      if (sparkP > 0) {
        const sparkR = 1 + 0.12 * Math.sin(t * 9);
        const drawStar = (x, y, rad, col) => {
          c.save();
          c.translate(x, y);
          c.scale(sparkP * sparkR, sparkP * sparkR);
          c.fillStyle = col;
          c.beginPath();
          for (let i = 0; i < 8; i++) {
            const ang = (i * Math.PI) / 4;
            const d = i % 2 === 0 ? rad : rad * 0.34;
            i === 0 ? c.moveTo(Math.cos(ang) * d, Math.sin(ang) * d) : c.lineTo(Math.cos(ang) * d, Math.sin(ang) * d);
          }
          c.closePath();
          c.fill();
          c.restore();
        };
        const halfW = Math.min(maxW * 0.46, fit.size * 2.7);
        drawStar(-halfW - 38 * u, -fit.size * 0.58, 26 * u, '#ffffff');
        drawStar(halfW + 34 * u, -fit.size * 0.36, 20 * u, params.fillColor);
        drawStar(halfW - 24 * u, fit.size * 0.72, 18 * u, '#ffffff');
      }

      // Top sticker pill tag
      if (params.tag) {
        const tagFont = fontSpec('sans', 32 * u, '900');
        c.font = tagFont;
        const tw = c.measureText(params.tag).width;
        const pw = tw + 44 * u;
        const ph = 52 * u;
        const ty = -((fit.lines.length - 1) * lineH) / 2 - fit.size * 0.88 - ph / 2;
        const tagPop = backOut(seg(t, 0.12, 0.48), 2.3);
        c.save();
        c.translate(-Math.min(180 * u, fit.size * 1.4), ty);
        c.rotate(-0.08);
        c.scale(tagPop, tagPop);
        // Hard sticker shadow
        c.fillStyle = params.strokeOuter;
        roundRectPath(c, -pw / 2 + 5 * u, -ph / 2 + 5 * u, pw, ph, 14 * u);
        c.fill();
        // Pill fill & white sticker rim
        c.fillStyle = params.badgeColor;
        c.strokeStyle = '#ffffff';
        c.lineWidth = 6 * u;
        roundRectPath(c, -pw / 2, -ph / 2, pw, ph, 14 * u);
        c.fill();
        c.stroke();
        c.fillStyle = '#ffffff';
        c.textAlign = 'center';
        c.textBaseline = 'middle';
        c.fillText(params.tag, 0, 2 * u);
        c.restore();
      }

      // Three-layer variety sticker typography
      fit.lines.forEach((line, i) => {
        const y = -((fit.lines.length - 1) * lineH) / 2 + i * lineH;
        c.font = fit.font;
        c.textAlign = 'center';
        c.textBaseline = 'middle';
        c.lineJoin = 'round';
        c.lineCap = 'round';

        // Layer 1: solid offset comic shadow
        c.fillStyle = params.strokeOuter;
        c.strokeStyle = params.strokeOuter;
        c.lineWidth = fit.size * 0.28;
        c.strokeText(line, 11 * u, y + 12 * u);
        c.fillText(line, 11 * u, y + 12 * u);

        // Layer 2: thick white die-cut sticker rim
        c.strokeStyle = '#ffffff';
        c.lineWidth = fit.size * 0.25;
        c.strokeText(line, 0, y);

        // Layer 3: crisp dark inner outline
        c.strokeStyle = params.strokeOuter;
        c.lineWidth = fit.size * 0.11;
        c.strokeText(line, 0, y);

        // Layer 4: vertical glossy gradient face
        const fg = c.createLinearGradient(0, y - fit.size * 0.48, 0, y + fit.size * 0.48);
        fg.addColorStop(0, '#fff7cf');
        fg.addColorStop(0.45, params.fillColor);
        fg.addColorStop(1, mix(params.fillColor, '#e07a16', 0.35));
        c.fillStyle = fg;
        c.fillText(line, 0, y);
      });

      c.restore();
    },
  },

  // 5. 赛博霓虹灯管花字
  {
    id: 'typo.neon-sign-pulse',
    track: 'code',
    category: 'typography',
    name: '赛博霓虹灯管花字',
    nameEn: 'Neon Tube Ignition Sign',
    description: '通电频闪点亮 + 多层辉光灯管 + 柔和呼吸脉冲，适合夜景、科技、音乐卡点画面',
    tags: ['花字', '霓虹', '发光', '赛博', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 3.0,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'text', label: '霓虹文案', type: 'text', default: 'MIDNIGHT' },
      { key: 'subtext', label: '中文副标', type: 'text', default: '午夜影棚 · 霓虹实景光' },
      { key: 'tubeColor', label: '灯管色', type: 'color', default: '#3df5ff' },
      { key: 'accentColor', label: '辅管色', type: 'color', default: '#ff4f7b' },
      { key: 'showFrame', label: '霓虹边框', type: 'boolean', default: true },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitAlpha(t, duration, 0.3);
      if (outA <= 0.001) return;

      // Realistic neon ignition flicker envelope
      const f = Math.floor(t * 24);
      let power = 1;
      if (t < 0.65) {
        const h = hash(f, 19);
        power = t < 0.14 ? (h > 0.55 ? 0.9 : 0.12) : t < 0.36 ? (h > 0.35 ? 1.0 : 0.18) : (h > 0.18 ? 1.0 : 0.45);
      } else {
        power = 0.88 + 0.12 * Math.sin(t * 4.2);
      }

      const maxW = width - st.safeX * 2.2;
      const fit = fitText(c, params.text, maxW * 0.82, (st.isPortrait ? 116 : 138) * u, 'display', { weight: '800', maxLines: 1 });
      c.font = fit.font;
      const tw = c.measureText(fit.lines[0]).width;
      const frameW = Math.min(maxW, Math.max(tw + 120 * u, 420 * u));
      const frameH = fit.size * 1.95;

      c.save();
      c.globalAlpha = outA;

      // Optional glass tube outer border
      if (params.showFrame) {
        const fx = st.cx - frameW / 2;
        const fy = st.cy - frameH / 2 - 6 * u;
        const frameP = 0.72 + 0.28 * Math.sin(t * 3.1 + 1.2);
        c.save();
        roundRectPath(c, fx, fy, frameW, frameH, 22 * u);
        c.strokeStyle = rgba(params.accentColor, 0.22 * frameP);
        c.lineWidth = 22 * u;
        c.stroke();
        c.strokeStyle = rgba(params.accentColor, 0.85 * frameP);
        c.lineWidth = 7 * u;
        c.shadowColor = params.accentColor;
        c.shadowBlur = 32 * u;
        c.stroke();
        c.shadowBlur = 0;
        c.strokeStyle = rgba('#ffeef2', 0.92 * frameP);
        c.lineWidth = 2.4 * u;
        c.stroke();
        c.restore();
      }

      drawGlow(c, st.cx, st.cy - 10 * u, frameW * 0.56, params.tubeColor, 0.24 * power, true);

      const drawTubeText = (str, y, font, color, coreAlpha) => {
        c.save();
        c.font = font;
        c.textAlign = 'center';
        c.textBaseline = 'middle';
        // Dark unlit tube backing so transparent export stays readable on bright footage
        c.strokeStyle = 'rgba(10,14,18,0.68)';
        c.lineWidth = 10 * u;
        c.lineJoin = 'round';
        c.strokeText(str, st.cx, y);

        // Wide bloom
        c.fillStyle = rgba(color, 0.35 * power);
        c.shadowColor = color;
        c.shadowBlur = 42 * u * power;
        c.fillText(str, st.cx, y);
        // Tight halo
        c.shadowBlur = 14 * u * power;
        c.fillStyle = rgba(color, 0.88 * power);
        c.fillText(str, st.cx, y);
        // White-hot gas core
        c.shadowBlur = 0;
        c.fillStyle = rgba('#f4ffff', coreAlpha * power);
        c.fillText(str, st.cx, y);
        c.restore();
      };

      drawTubeText(fit.lines[0], st.cy - 18 * u, fit.font, params.tubeColor, 0.95);

      if (params.subtext) {
        drawTubeText(
          params.subtext,
          st.cy + fit.size * 0.56,
          fontSpec('sans', 30 * u, '700'),
          params.accentColor,
          0.9,
        );
      }

      c.restore();
    },
  },

  // 6. 杂志封面遮罩升起
  {
    id: 'typo.magazine-editorial',
    track: 'code',
    category: 'typography',
    name: '杂志封面遮罩升起',
    nameEn: 'Editorial Mask Rise Title',
    description: '基线隐形槽丝滑升起 + 几何分割线展开 + 刊号与英文副标，高级杂志纪实感',
    tags: ['花字', '杂志', '极简', '高级感', '遮罩升起', '透明叠层'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/typo.js (TY.rise)' },
    defaultDuration: 2.8,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'kicker', label: '顶栏刊号', type: 'text', default: 'ISSUE 04 · VISUAL CRAFT' },
      { key: 'title', label: '主标题', type: 'text', default: '用镜头讲好故事' },
      { key: 'subtitle', label: '底部副标', type: 'text', default: '光影、节奏与留白的现代语法' },
      { key: 'color', label: '主色', type: 'color', default: '#f5f1e8' },
      { key: 'accent', label: '细线强调色', type: 'color', default: '#e5a93c' },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitAlpha(t, duration, 0.28);
      if (outA <= 0.001) return;

      const x0 = st.safeX * 1.45;
      const maxW = width - st.safeX * 2.9;

      c.save();
      c.globalAlpha = outA;

      // Vertical editorial accent rule
      const vP = expoOut(seg(t, 0.04, 0.45));
      c.fillStyle = params.accent;
      c.fillRect(x0, st.cy - 135 * u, 6 * u, 250 * u * vP);

      const textX = x0 + 34 * u;
      // Kicker
      const kP = expoOut(seg(t, 0.14, 0.6));
      if (params.kicker && kP > 0) {
        c.save();
        c.beginPath();
        c.rect(textX - 6 * u, st.cy - 136 * u, maxW, 42 * u);
        c.clip();
        drawTrackedText(c, params.kicker, textX, st.cy - 114 * u + (1 - kP) * 34 * u, {
          font: fontSpec('mono', 22 * u, '600'),
          fill: params.accent,
          track: 4 * u,
          align: 'left',
        });
        c.restore();
      }

      // Main headline mask rise
      const fit = fitText(c, params.title, maxW - 34 * u, (st.isPortrait ? 92 : 108) * u, 'serif', { weight: '700', maxLines: 1 });
      const tP = expoOut(seg(t, 0.22, 0.78));
      const titleY = st.cy - 14 * u;
      c.save();
      c.beginPath();
      c.rect(textX - 8 * u, titleY - fit.size * 0.72, maxW, fit.size * 1.38);
      c.clip();
      c.font = fit.font;
      c.textAlign = 'left';
      c.textBaseline = 'middle';
      c.shadowColor = 'rgba(0,0,0,0.45)';
      c.shadowBlur = 18 * u;
      c.fillStyle = params.color;
      c.fillText(fit.lines[0], textX, titleY + (1 - tP) * fit.size * 1.18);
      c.restore();

      // Horizontal hairline divider
      const lP = expoOut(seg(t, 0.42, 0.92));
      c.fillStyle = rgba(params.color, 0.42);
      c.fillRect(textX, st.cy + 58 * u, (maxW - 34 * u) * lP, Math.max(1.5, 2 * u));

      // Subtitle mask rise from above slot
      const sP = expoOut(seg(t, 0.56, 1.05));
      if (params.subtitle && sP > 0) {
        c.save();
        c.beginPath();
        c.rect(textX - 6 * u, st.cy + 70 * u, maxW, 56 * u);
        c.clip();
        drawTrackedText(c, params.subtitle, textX, st.cy + 98 * u - (1 - sP) * 34 * u, {
          font: fontSpec('sans', 30 * u, '500'),
          fill: rgba(params.color, 0.9),
          track: 2 * u,
          align: 'left',
        });
        c.restore();
      }

      c.restore();
    },
  },

  // 7. 复古终端打字机花字
  {
    id: 'typo.typewriter-terminal',
    track: 'code',
    category: 'typography',
    name: '复古终端打字机花字',
    nameEn: 'Terminal Typewriter Reveal',
    description: '12fps 一拍二步进打字机 + 等宽闪烁光标 + 简洁命令行顶栏，适合科技/编程/数据解析',
    tags: ['花字', '打字机', '科技', '终端', '等宽', '透明叠层'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/typo.js (TY.typedCount)' },
    defaultDuration: 3.0,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'prompt', label: '命令前缀', type: 'text', default: '$ render --mode' },
      { key: 'text', label: '输出内容', type: 'text', default: 'ALPHA_WEBM_READY' },
      { key: 'note', label: '状态注释', type: 'text', default: '// deterministic 60fps verified' },
      { key: 'speed', label: '打字速度(字/秒)', type: 'number', default: 13, min: 4, max: 30, step: 1 },
      { key: 'accent', label: '高亮色', type: 'color', default: '#66d98a' },
      { key: 'panelAlpha', label: '底板不透明度', type: 'number', default: 0.86, min: 0.3, max: 1, step: 0.02 },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitAlpha(t, duration, 0.24);
      if (outA <= 0.001) return;

      const boxW = Math.min(width - st.safeX * 2.2, 1140 * u);
      const boxH = 290 * u;
      const bx = st.cx - boxW / 2;
      const by = st.cy - boxH / 2;
      const openP = expoOut(seg(t, 0, 0.28));

      c.save();
      c.globalAlpha = openP * outA;
      c.translate(st.cx, st.cy);
      c.scale(lerp(0.94, 1, openP), lerp(0.94, 1, openP));
      c.translate(-st.cx, -st.cy);

      // Terminal body
      c.save();
      c.shadowColor = 'rgba(0,0,0,0.48)';
      c.shadowBlur = 40 * u;
      c.shadowOffsetY = 16 * u;
      c.fillStyle = rgba('#0f1318', params.panelAlpha);
      c.strokeStyle = rgba('#f0ece1', 0.16);
      c.lineWidth = 2 * u;
      roundRectPath(c, bx, by, boxW, boxH, 16 * u);
      c.fill();
      c.stroke();
      c.restore();

      // Top header bar
      c.fillStyle = rgba('#1c222b', 0.92);
      roundRectPath(c, bx + 2 * u, by + 2 * u, boxW - 4 * u, 48 * u, 14 * u);
      c.fill();
      ['#e26352', '#e5a93c', '#5bc17e'].forEach((col, i) => {
        c.fillStyle = col;
        c.beginPath();
        c.arc(bx + 30 * u + i * 24 * u, by + 26 * u, 7 * u, 0, Math.PI * 2);
        c.fill();
      });
      c.font = fontSpec('mono', 19 * u, '500');
      c.fillStyle = rgba('#d4d8df', 0.65);
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.fillText('motioncraft — zsh', st.cx, by + 26 * u);

      // Line 1: prompt command typed at 12fps step
      const tStep = step(t, 12);
      const pChars = Array.from(params.prompt || '');
      const count1 = clamp(Math.floor(Math.max(0, tStep - 0.18) * params.speed), 0, pChars.length);
      const line1 = pChars.slice(0, count1).join('');

      c.font = fontSpec('mono', 28 * u, '600');
      c.textAlign = 'left';
      c.fillStyle = params.accent;
      c.fillText(line1, bx + 42 * u, by + 106 * u);

      // Line 2: main output typed after prompt
      const tStart2 = 0.25 + pChars.length / Math.max(6, params.speed) + 0.12;
      const outChars = Array.from(params.text || '');
      const count2 = clamp(Math.floor(Math.max(0, tStep - tStart2) * params.speed), 0, outChars.length);
      const line2 = outChars.slice(0, count2).join('');

      const mainFit = fitText(c, params.text || ' ', boxW - 110 * u, 60 * u, 'mono', { weight: '700', maxLines: 1 });
      c.font = mainFit.font;
      c.fillStyle = '#f5f2e8';
      const y2 = by + 178 * u;
      c.fillText(line2, bx + 42 * u, y2);

      // Blinking block cursor
      const blink = Math.floor(t * 2.4) % 2 === 0;
      if (blink || t < tStart2 + outChars.length / params.speed) {
        if (count1 < pChars.length) {
          c.font = fontSpec('mono', 28 * u, '600');
          const cx = bx + 46 * u + c.measureText(line1).width;
          c.fillStyle = params.accent;
          c.fillRect(cx, by + 91 * u, 16 * u, 30 * u);
        } else {
          c.font = mainFit.font;
          const cx = bx + 48 * u + c.measureText(line2).width;
          c.fillStyle = params.accent;
          c.fillRect(cx, y2 - mainFit.size * 0.44, Math.max(18 * u, mainFit.size * 0.42), mainFit.size * 0.88);
        }
      }

      // Line 3: muted note after main output finishes
      const noteP = ss(t, tStart2 + 0.35, tStart2 + 0.75);
      if (params.note && noteP > 0) {
        c.save();
        c.globalAlpha = noteP * 0.72 * outA;
        c.font = fontSpec('mono', 22 * u, '400');
        c.fillStyle = '#9ea7b4';
        c.fillText(params.note, bx + 42 * u, by + 244 * u);
        c.restore();
      }

      c.restore();
    },
  },

  // 8. 朱砂印章盖戳花字
  {
    id: 'typo.stamp-seal-drop',
    track: 'code',
    category: 'typography',
    name: '朱砂印章盖戳花字',
    nameEn: 'Vermilion Seal Stamp Drop',
    description: '高空重砸落印 + 双线古风方印框 + 确定性噪点印泥斑驳纹理，适合国风、认证、定论盖章',
    tags: ['花字', '印章', '国风', '盖戳', '砸入', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 2.4,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'text', label: '印章文字(2-4字)', type: 'text', default: '实锤定论' },
      { key: 'layout', label: '排布方式', type: 'select', default: 'square', options: [{ label: '四字方印', value: 'square' }, { label: '横向条印', value: 'bar' }] },
      { key: 'color', label: '印泥色', type: 'color', default: '#c83c28' },
      { key: 'angle', label: '歪斜角度', type: 'number', default: -8, min: -25, max: 25, step: 1 },
      { key: 'wear', label: '斑驳做旧', type: 'number', default: 0.45, min: 0, max: 1, step: 0.05 },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitAlpha(t, duration, 0.28);
      if (outA <= 0.001) return;

      const hitT = 0.14;
      if (t < hitT) return;
      const sc = slamK((t - hitT) / 0.16, 2.25, 0.94);
      const inkA = clamp((t - hitT) / 0.04) * outA;

      // Render stamp into offscreen canvas so we can punch out deterministic ink wear cleanly
      const S = Math.round((params.layout === 'square' ? 380 : 640) * u);
      const SH = Math.round((params.layout === 'square' ? 380 : 210) * u);
      const off = scratch('stamp_seal', S, SH);
      const g = off.getContext('2d');

      const pad = 16 * u;
      g.strokeStyle = params.color;
      g.lineWidth = 14 * u;
      roundRectPath(g, pad, pad, S - pad * 2, SH - pad * 2, 18 * u);
      g.stroke();

      g.lineWidth = 4 * u;
      roundRectPath(g, pad + 18 * u, pad + 18 * u, S - (pad + 18 * u) * 2, SH - (pad + 18 * u) * 2, 8 * u);
      g.stroke();

      const chars = Array.from(params.text || '印');
      g.fillStyle = params.color;
      g.textAlign = 'center';
      g.textBaseline = 'middle';

      if (params.layout === 'square' && chars.length === 4) {
        const fs = S * 0.31;
        g.font = fontSpec('serif', fs, '900');
        // Traditional right-to-left vertical reading order: top-right, bottom-right, top-left, bottom-left
        g.fillText(chars[0], S * 0.67, SH * 0.34);
        g.fillText(chars[1], S * 0.67, SH * 0.68);
        g.fillText(chars[2], S * 0.33, SH * 0.34);
        g.fillText(chars[3], S * 0.33, SH * 0.68);
      } else {
        const fit = fitText(g, params.text, S - 92 * u, SH * 0.56, 'serif', { weight: '900', maxLines: 1 });
        g.font = fit.font;
        g.fillText(fit.lines[0], S / 2, SH / 2 + 4 * u);
      }

      // Deterministic distressing speckles using destination-out
      if (params.wear > 0) {
        const r = rng(404);
        g.globalCompositeOperation = 'destination-out';
        const speckCount = Math.round(420 * params.wear);
        for (let i = 0; i < speckCount; i++) {
          g.fillStyle = `rgba(0,0,0,${(0.35 + r() * 0.6).toFixed(2)})`;
          g.beginPath();
          g.arc(r() * S, r() * SH, (0.8 + r() * 4.4) * u, 0, Math.PI * 2);
          g.fill();
        }
        g.globalCompositeOperation = 'source-over';
      }

      // Dust ring puff on impact
      const puffT = seg(t, hitT + 0.06, hitT + 0.52);
      if (puffT > 0 && puffT < 1) {
        c.save();
        c.globalAlpha = (1 - puffT) * 0.35 * outA;
        c.strokeStyle = params.color;
        c.lineWidth = Math.max(1, 6 * u * (1 - puffT));
        c.beginPath();
        c.arc(st.cx, st.cy, Math.max(S, SH) * (0.48 + puffT * 0.35), 0, Math.PI * 2);
        c.stroke();
        c.restore();
      }

      c.save();
      c.globalAlpha = inkA;
      c.translate(st.cx, st.cy);
      c.rotate((params.angle * Math.PI) / 180);
      c.scale(sc, sc);
      c.shadowColor = 'rgba(0,0,0,0.38)';
      c.shadowBlur = 18 * u;
      c.shadowOffsetY = 8 * u;
      c.drawImage(off, -S / 2, -SH / 2, S, SH);
      c.restore();
    },
  },

  // 9. 等宽数字跳动数据卡
  {
    id: 'typo.counter-kpi-card',
    track: 'code',
    category: 'typography',
    name: '等宽数字跳动数据卡',
    nameEn: 'Tabular KPI Counter Card',
    description: '等宽数字滚升不抖动 + 千分位自动格式化 + 涨跌趋势徽章，适合财经、评测与数据科普',
    tags: ['花字', '数字', '数据卡', '等宽', '财经', '透明叠层'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/typo.js (TY.count / TY.tabular)' },
    defaultDuration: 2.8,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'label', label: '指标名称', type: 'text', default: '全网播放量突破' },
      { key: 'from', label: '起始数值', type: 'number', default: 12000, min: 0, max: 10000000, step: 1000 },
      { key: 'to', label: '目标数值', type: 'number', default: 1284500, min: 0, max: 10000000, step: 1000 },
      { key: 'prefix', label: '前缀', type: 'text', default: '' },
      { key: 'suffix', label: '单位后缀', type: 'text', default: '+' },
      { key: 'trend', label: '涨跌标签', type: 'text', default: '▲ +248.6% 环比' },
      { key: 'accent', label: '强调色', type: 'color', default: '#e5a93c' },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitAlpha(t, duration, 0.25);
      if (outA <= 0.001) return;

      const inP = expoOut(seg(t, 0, 0.35));
      const cardW = Math.min(width - st.safeX * 2.2, 860 * u);
      const cardH = 340 * u;
      const x = st.cx - cardW / 2;
      const y = st.cy - cardH / 2 + (1 - inP) * 32 * u;

      c.save();
      c.globalAlpha = inP * outA;

      // Dark frosted card
      c.save();
      c.shadowColor = 'rgba(0,0,0,0.45)';
      c.shadowBlur = 42 * u;
      c.shadowOffsetY = 16 * u;
      c.fillStyle = 'rgba(15, 18, 24, 0.88)';
      c.strokeStyle = rgba(params.accent, 0.42);
      c.lineWidth = 2.5 * u;
      roundRectPath(c, x, y, cardW, cardH, 24 * u);
      c.fill();
      c.stroke();
      c.restore();

      // Accent top bar
      c.fillStyle = params.accent;
      roundRectPath(c, x + 44 * u, y + 36 * u, 42 * u, 6 * u, 3 * u);
      c.fill();

      // Label
      c.font = fontSpec('sans', 30 * u, '600');
      c.fillStyle = 'rgba(235,232,223,0.78)';
      c.textAlign = 'left';
      c.textBaseline = 'middle';
      c.fillText(params.label, x + 102 * u, y + 39 * u);

      // Tabular counter
      const countP = expoOut(seg(t, 0.14, 1.55));
      const val = lerp(params.from, params.to, countP);
      const displayStr = `${params.prefix || ''}${formatNumber(val, 0, true)}${params.suffix || ''}`;
      const numSize = Math.min(118 * u, (cardW - 88 * u) / Math.max(5.5, displayStr.length * 0.66));
      c.font = fontSpec('mono', numSize, '800');
      c.fillStyle = '#faf6ed';
      c.textBaseline = 'middle';
      drawTabularText(c, displayStr, x + 44 * u, y + 178 * u, { align: 'left' });

      // Progress track bar
      const barW = cardW - 88 * u;
      c.fillStyle = 'rgba(255,255,255,0.1)';
      roundRectPath(c, x + 44 * u, y + 258 * u, barW, 8 * u, 4 * u);
      c.fill();
      c.fillStyle = params.accent;
      roundRectPath(c, x + 44 * u, y + 258 * u, Math.max(8 * u, barW * countP), 8 * u, 4 * u);
      c.fill();

      // Trend pill
      const trP = ss(t, 0.45, 0.85);
      if (params.trend && trP > 0) {
        c.save();
        c.globalAlpha = trP * outA;
        c.font = fontSpec('mono', 24 * u, '700');
        const tw = c.measureText(params.trend).width + 32 * u;
        c.fillStyle = rgba(params.accent, 0.18);
        c.strokeStyle = rgba(params.accent, 0.55);
        c.lineWidth = 1.5 * u;
        roundRectPath(c, x + cardW - 44 * u - tw, y + 20 * u, tw, 42 * u, 21 * u);
        c.fill();
        c.stroke();
        c.fillStyle = params.accent;
        c.textAlign = 'center';
        c.fillText(params.trend, x + cardW - 44 * u - tw / 2, y + 42 * u);
        c.restore();
      }

      c.restore();
    },
  },

  // 10. 高光双语科普字幕
  {
    id: 'typo.bilingual-sub-glow',
    track: 'code',
    category: 'typography',
    name: '高光双语科普字幕',
    nameEn: 'Highlighted Bilingual Subtitle',
    description: '内置 {金色重点词} 与 {!红色警示词} 标记语法，中英双行排版，兼容 Vibe 知识短片风格',
    tags: ['花字', '字幕', '双语', '科普', '高亮', '透明叠层'],
    source: { type: 'adapted', origin: 'vibe-knowledge-film (MIT)', ref: 'engine/vk-kit.js (subs / parseMark)' },
    defaultDuration: 3.0,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'zh', label: '中文字幕({金}/{!红})', type: 'text', default: '真正决定质感的，是{光比}与{!节奏}。' },
      { key: 'en', label: '英文字幕', type: 'text', default: 'Contrast and rhythm are what truly shape the mood.' },
      { key: 'goldColor', label: '金色高亮', type: 'color', default: '#f5d484' },
      { key: 'redColor', label: '红色警示', type: 'color', default: '#f05a46' },
      { key: 'position', label: '垂直位置', type: 'select', default: 'bottom', options: [{ label: '底部字幕区', value: 'bottom' }, { label: '画面居中', value: 'center' }] },
      { key: 'backdropBar', label: '柔光衬底', type: 'boolean', default: true },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitAlpha(t, duration, 0.3);
      if (outA <= 0.001) return;

      // Parse {gold} and {!red} markers
      const tokens = [];
      let tone = 'base';
      const raw = String(params.zh || '');
      for (let i = 0; i < raw.length; i++) {
        const ch = raw[i];
        if (ch === '{') {
          if (raw[i + 1] === '!') { tone = 'red'; i++; }
          else tone = 'gold';
        } else if (ch === '}') {
          tone = 'base';
        } else {
          tokens.push({ ch, tone });
        }
      }

      const baseY = params.position === 'bottom' ? height - (st.isPortrait ? 250 : 145) * u : st.cy - 12 * u;
      const maxW = width - st.safeX * 2.2;
      const plainStr = tokens.map((x) => x.ch).join('');
      const baseSize = (st.isPortrait ? 48 : 50) * u;
      const fit = fitText(c, plainStr, maxW, baseSize, 'serif', { weight: '600', maxLines: 1 });
      const size = fit.size;
      const track = 4 * u;
      const font = fontSpec('serif', size, '600');

      if (params.backdropBar) {
        const barH = 175 * u;
        const bg = c.createLinearGradient(0, baseY - barH * 0.55, 0, baseY + barH * 0.65);
        bg.addColorStop(0, 'rgba(8,10,14,0)');
        bg.addColorStop(0.5, rgba('#080a0e', 0.52 * outA * ss(t, 0, 0.25)));
        bg.addColorStop(1, 'rgba(8,10,14,0)');
        c.fillStyle = bg;
        c.fillRect(0, baseY - barH * 0.55, width, barH * 1.2);
      }

      c.save();
      c.font = font;
      c.textAlign = 'left';
      c.textBaseline = 'middle';
      const widths = tokens.map((tk) => c.measureText(tk.ch).width);
      const totalW = widths.reduce((a, b) => a + b, 0) + Math.max(0, tokens.length - 1) * track;
      let cx = st.cx - totalW / 2;

      tokens.forEach((tk, i) => {
        const p = ss(t, 0.05 + i * 0.045, 0.34 + i * 0.045);
        if (p > 0.004) {
          const color = tk.tone === 'gold' ? params.goldColor : tk.tone === 'red' ? params.redColor : '#f7f5f0';
          c.save();
          c.globalAlpha = p * outA;
          const b = (1 - p) * 6 * u;
          if (b > 0.3) c.filter = `blur(${b.toFixed(1)}px)`;
          c.shadowColor = tk.tone === 'base' ? 'rgba(0,0,0,0.8)' : rgba(color, 0.72);
          c.shadowBlur = tk.tone === 'base' ? 12 * u : 20 * u;
          c.shadowOffsetY = tk.tone === 'base' ? 2 * u : 0;
          c.fillStyle = color;
          c.fillText(tk.ch, cx, baseY + (1 - p) * 10 * u);
          c.restore();
        }
        cx += widths[i] + track;
      });

      // English companion line slightly delayed
      const enP = ss(t, 0.25, 0.65);
      if (params.en && enP > 0) {
        c.save();
        c.globalAlpha = enP * 0.78 * outA;
        drawTrackedText(c, params.en, st.cx, baseY + size * 1.15, {
          font: fontSpec('serif', 26 * u, '400', 'italic'),
          fill: '#d9d6cf',
          track: 1.5 * u,
        });
        c.restore();
      }

      c.restore();
    },
  },

  // 11. RGB 错位故障切割花字
  {
    id: 'typo.glitch-slice-title',
    track: 'code',
    category: 'typography',
    name: 'RGB 错位故障切割花字',
    nameEn: 'Glitch Slice Chromatic Title',
    description: '水平扫描切片随机位移 + 红青色差重影脉冲，适合悬疑、反转、数码故障风格',
    tags: ['花字', '故障', 'RGB', '切片', '科技', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 2.2,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'text', label: '故障文字', type: 'text', default: 'SIGNAL LOST' },
      { key: 'subtext', label: '警示副标', type: 'text', default: '画面信号被劫持 · 正在重连' },
      { key: 'intensity', label: '故障强度', type: 'number', default: 1.0, min: 0.2, max: 2.0, step: 0.1 },
      { key: 'colorA', label: '重影色 A', type: 'color', default: '#ff3b5c' },
      { key: 'colorB', label: '重影色 B', type: 'color', default: '#3df5ff' },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitAlpha(t, duration, 0.2);
      if (outA <= 0.001) return;

      const f = Math.floor(t * 20);
      const r = rng(f * 37 + 13);
      // Heavy bursts on entry, exit, and brief mid-glitches
      const burst =
        t < 0.35 || t > duration - 0.32 || hash(f >> 1, 77) > 0.72
          ? params.intensity
          : params.intensity * 0.14;

      const base = scratch('glitch_base', width, height);
      const bg = base.getContext('2d');
      const maxW = width - st.safeX * 2.2;
      const fit = fitText(bg, params.text, maxW, (st.isPortrait ? 114 : 138) * u, 'display', { weight: '900', maxLines: 1 });
      bg.font = fit.font;
      bg.textAlign = 'center';
      bg.textBaseline = 'middle';
      bg.fillStyle = '#f8f8f5';
      bg.fillText(fit.lines[0], st.cx, st.cy - 18 * u);

      const drawColorLayer = (col, dx, dy, alpha) => {
        const layer = scratch('glitch_col', width, height);
        const lg = layer.getContext('2d');
        lg.drawImage(base, 0, 0);
        lg.globalCompositeOperation = 'source-in';
        lg.fillStyle = col;
        lg.fillRect(0, 0, width, height);
        c.save();
        c.globalAlpha = alpha * outA;
        c.globalCompositeOperation = 'lighter';
        c.drawImage(layer, dx, dy);
        c.restore();
      };

      const shift = 14 * u * burst;
      drawColorLayer(params.colorA, -shift * (0.6 + r() * 0.6), (r() - 0.5) * 4 * u * burst, 0.85);
      drawColorLayer(params.colorB, shift * (0.6 + r() * 0.6), (r() - 0.5) * 4 * u * burst, 0.85);

      // Slice main white text horizontally
      const bandTop = st.cy - fit.size * 0.85;
      const bandH = fit.size * 1.45;
      const slices = 11;
      const sliceH = bandH / slices;
      c.save();
      c.globalAlpha = outA;
      for (let i = 0; i < slices; i++) {
        const sy = bandTop + i * sliceH;
        const doGlitch = r() < 0.45 * clamp(burst, 0, 1.2);
        const ox = doGlitch ? (r() - 0.5) * 58 * u * burst : 0;
        c.drawImage(base, 0, sy, width, sliceH + 1, ox, sy, width, sliceH + 1);
      }

      // Stray scanbar noise lines
      if (burst > 0.3) {
        const count = Math.round(6 * burst);
        for (let i = 0; i < count; i++) {
          c.fillStyle = i % 2 === 0 ? rgba(params.colorB, 0.75) : rgba('#ffffff', 0.8);
          const lx = st.cx + (r() - 0.5) * width * 0.68;
          const ly = bandTop + r() * bandH;
          c.fillRect(lx, ly, (80 + r() * 240) * u, (2 + r() * 4) * u);
        }
      }

      if (params.subtext) {
        c.globalAlpha = ss(t, 0.12, 0.35) * outA;
        drawTrackedText(c, params.subtext, st.cx, st.cy + fit.size * 0.68, {
          font: fontSpec('mono', 26 * u, '600'),
          fill: params.colorB,
          track: 4 * u,
        });
      }
      c.restore();
    },
  },

  // 12. 访谈人物信息条 Lower Third
  {
    id: 'typo.ribbon-lower-third',
    track: 'code',
    category: 'typography',
    name: '访谈人物信息条',
    nameEn: 'Broadcast Ribbon Lower Third',
    description: '强调色竖标先入 + 磨砂深底板向右展开 + 姓名与头衔错峰遮罩揭示，访谈/口播必备',
    tags: ['花字', '信息条', '访谈', '人物介绍', 'Lower Third', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 3.4,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'name', label: '姓名/标题', type: 'text', default: '耳朵Kerber' },
      { key: 'role', label: '身份/副标', type: 'text', default: '科技科普创作者 · 视觉导演' },
      { key: 'accent', label: '竖标颜色', type: 'color', default: '#e5a93c' },
      { key: 'panelColor', label: '底板颜色', type: 'color', default: '#11151b' },
      { key: 'align', label: '停靠位置', type: 'select', default: 'left', options: [{ label: '左下角', value: 'left' }, { label: '居中偏下', value: 'center' }] },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const inBar = expoOut(seg(t, 0, 0.28));
      const inPanel = expoOut(seg(t, 0.14, 0.56));
      const outP = cubicInOut(seg(t, Math.max(0, duration - 0.36), duration));
      const vis = 1 - outP;
      if (vis <= 0.001) return;

      const nameFont = fontSpec('sans', 52 * u, '800');
      const roleFont = fontSpec('sans', 27 * u, '500');
      c.font = nameFont;
      const nw = c.measureText(params.name).width;
      c.font = roleFont;
      const rw = c.measureText(params.role).width;
      const panelW = Math.min(width - st.safeX * 2, Math.max(nw, rw) + 96 * u);
      const panelH = 142 * u;

      const baseX = params.align === 'center' ? st.cx - panelW / 2 : st.safeX * 1.2;
      const baseY = height - (st.isPortrait ? 310 : 196) * u;

      c.save();
      c.globalAlpha = clamp(vis * 1.2);

      // Expanding backing ribbon clipped by panel progress
      const drawW = panelW * inPanel * vis;
      if (drawW > 2) {
        c.save();
        c.beginPath();
        c.rect(baseX, baseY - 12 * u, drawW, panelH + 28 * u);
        c.clip();

        c.shadowColor = 'rgba(0,0,0,0.45)';
        c.shadowBlur = 26 * u;
        c.shadowOffsetY = 8 * u;
        c.fillStyle = rgba(params.panelColor, 0.9);
        roundRectPath(c, baseX, baseY, panelW, panelH, 10 * u);
        c.fill();
        c.shadowColor = 'transparent';

        // Fine hairline top accent
        c.fillStyle = rgba(params.accent, 0.45);
        c.fillRect(baseX, baseY, panelW, 2.5 * u);

        // Text slots
        const tx = baseX + 38 * u;
        const nameP = expoOut(seg(t, 0.24, 0.64));
        const roleP = expoOut(seg(t, 0.36, 0.78));

        c.font = nameFont;
        c.textAlign = 'left';
        c.textBaseline = 'middle';
        c.fillStyle = '#f8f5ee';
        c.fillText(params.name, tx + (1 - nameP) * -28 * u, baseY + 52 * u);

        c.font = roleFont;
        c.fillStyle = params.accent;
        c.fillText(params.role, tx + (1 - roleP) * -20 * u, baseY + 104 * u);
        c.restore();
      }

      // Leading vertical accent bar
      c.fillStyle = params.accent;
      const barH = panelH * inBar * vis;
      roundRectPath(c, baseX - 14 * u, baseY + (panelH - barH) / 2, 10 * u, Math.max(0, barH), 5 * u);
      c.fill();

      c.restore();
    },
  },

  // 13. 综艺爆炸框花字
  {
    id: 'typo.hanazi-burst',
    track: 'code',
    category: 'typography',
    name: '综艺爆炸框花字',
    nameEn: 'Variety Burst Frame Caption',
    description: '锯齿爆炸框 + 高速放射速度线 + 三层粗描边，约 8 帧内 0→1.15→1.0 炸出情绪峰值',
    tags: ['花字', '综艺', '爆炸框', '速度线', '震惊', '透明叠层'],
    source: { type: 'adapted', origin: 'mg-styles-15 (MIT)', ref: 'prompts/18-hanazi.md' },
    defaultDuration: 2.2,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'text', label: '爆炸文案', type: 'text', default: '震惊!!' },
      { key: 'badge', label: '角标小字', type: 'text', default: '名场面' },
      { key: 'burstColor', label: '爆炸框底色', type: 'color', default: '#ffe14d' },
      { key: 'strokeColor', label: '外描边色', type: 'color', default: '#e63946' },
      { key: 'textColor', label: '字面主色', type: 'color', default: '#e63946' },
      { key: 'spikes', label: '锯齿尖角数', type: 'number', default: 16, min: 10, max: 24, step: 2 },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitAlpha(t, duration, 0.2);
      if (outA <= 0.001) return;

      // Pop 0 -> 1.15 -> 1.0 in ~8 frames (0.27s at 30fps)
      const popT = t / 0.27;
      const scale = popT < 0.55
        ? lerp(0, 1.16, cubicOut(popT / 0.55))
        : popT < 1
          ? lerp(1.16, 1.0, cubicInOut((popT - 0.55) / 0.45))
          : 1 + 0.018 * Math.sin((t - 0.27) * 14);
      const jitX = Math.sin(step(t, 15) * 43) * 3.5 * u;
      const jitY = Math.cos(step(t, 15) * 37) * 2.5 * u;

      c.save();
      c.globalAlpha = outA * clamp(t / 0.04);
      c.translate(st.cx + jitX, st.cy + jitY);

      // Speed flash rays behind burst frame
      const r = rng(1807);
      const rayA = (1 - ss(t, 0.1, 0.7)) * 0.7 + 0.25;
      c.save();
      c.globalAlpha = rayA * outA;
      c.strokeStyle = '#ffffff';
      c.lineCap = 'round';
      for (let i = 0; i < 20; i++) {
        const ang = (i / 20) * Math.PI * 2 + (r() - 0.5) * 0.14;
        const r0 = (260 + r() * 70) * u;
        const r1 = (430 + r() * 190) * u;
        c.lineWidth = (4 + r() * 8) * u;
        c.beginPath();
        c.moveTo(Math.cos(ang) * r0, Math.sin(ang) * r0 * 0.76);
        c.lineTo(Math.cos(ang) * r1, Math.sin(ang) * r1 * 0.76);
        c.stroke();
      }
      c.restore();

      c.scale(scale, scale);

      // Jagged comic starburst polygon
      const rx = 310 * u;
      const ry = 175 * u;
      const n = Math.round(params.spikes);
      const drawBurstPath = (sx, sy, ox = 0, oy = 0) => {
        const sr = rng(912);
        c.beginPath();
        for (let i = 0; i < n * 2; i++) {
          const ang = (i / (n * 2)) * Math.PI * 2;
          const isTip = i % 2 === 0;
          const k = isTip ? 1.0 + (sr() - 0.35) * 0.22 : 0.72 + (sr() - 0.5) * 0.1;
          const px = ox + Math.cos(ang) * rx * sx * k;
          const py = oy + Math.sin(ang) * ry * sy * k;
          i === 0 ? c.moveTo(px, py) : c.lineTo(px, py);
        }
        c.closePath();
      };

      // Hard comic drop shadow
      drawBurstPath(1.03, 1.03, 12 * u, 14 * u);
      c.fillStyle = '#15161b';
      c.fill();

      // White die-cut rim
      drawBurstPath(1.06, 1.08);
      c.fillStyle = '#ffffff';
      c.fill();

      // Colored outer ring
      drawBurstPath(1.0, 1.0);
      c.fillStyle = params.burstColor;
      c.strokeStyle = params.strokeColor;
      c.lineWidth = 10 * u;
      c.lineJoin = 'round';
      c.fill();
      c.stroke();

      // Main multi-stroke hanazi text
      const maxW = rx * 1.48;
      const fit = fitText(c, params.text, maxW, (st.isPortrait ? 116 : 128) * u, 'sans', { weight: '900', maxLines: 1 });
      c.font = fit.font;
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.lineJoin = 'round';
      c.strokeStyle = '#15161b';
      c.lineWidth = fit.size * 0.24;
      c.strokeText(fit.lines[0], 5 * u, 7 * u);
      c.strokeStyle = '#ffffff';
      c.lineWidth = fit.size * 0.2;
      c.strokeText(fit.lines[0], 0, 0);
      c.fillStyle = params.textColor;
      c.fillText(fit.lines[0], 0, 0);

      if (params.badge) {
        const bf = fontSpec('sans', 28 * u, '900');
        c.font = bf;
        const bw = c.measureText(params.badge).width + 36 * u;
        c.save();
        c.translate(-rx * 0.56, -ry * 0.68);
        c.rotate(-0.16);
        c.fillStyle = params.strokeColor;
        c.strokeStyle = '#ffffff';
        c.lineWidth = 5 * u;
        roundRectPath(c, -bw / 2, -24 * u, bw, 48 * u, 24 * u);
        c.fill();
        c.stroke();
        c.fillStyle = '#ffffff';
        c.fillText(params.badge, 0, 2 * u);
        c.restore();
      }

      c.restore();
    },
  },

  // 14. 综艺逐字弹跳花字
  {
    id: 'typo.hanazi-char-bounce',
    track: 'code',
    category: 'typography',
    name: '综艺逐字弹跳花字',
    nameEn: 'Hanazi Character Bounce',
    description: '每字错开 2 帧弹跳入场 + 轻微旋转 + 停留期 Q 弹摇摆，附问号/汗滴/闪星装饰',
    tags: ['花字', '综艺', '逐字弹跳', '萌宠', 'Vlog', '透明叠层'],
    source: { type: 'adapted', origin: 'mg-styles-15 (MIT)', ref: 'prompts/18-hanazi.md' },
    defaultDuration: 2.8,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'text', label: '花字内容', type: 'text', default: '今日份快乐' },
      { key: 'deco', label: '角落装饰', type: 'select', default: 'sparkle', options: [{ label: '闪光星星', value: 'sparkle' }, { label: '问号反应', value: 'question' }, { label: '二次元汗滴', value: 'sweat' }] },
      { key: 'colorA', label: '字色 A', type: 'color', default: '#ff6b9d' },
      { key: 'colorB', label: '字色 B', type: 'color', default: '#ffe14d' },
      { key: 'strokeColor', label: '外描边色', type: 'color', default: '#1f232c' },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitAlpha(t, duration, 0.24);
      if (outA <= 0.001) return;

      const chars = Array.from(params.text || '嗨');
      const maxW = width - st.safeX * 2.2;
      const baseSize = (st.isPortrait ? 114 : 132) * u;
      const fit = fitText(c, params.text, maxW * 0.9, baseSize, 'sans', { weight: '900', maxLines: 1 });
      const size = fit.size;
      const font = fontSpec('sans', size, '900');
      c.font = font;
      const ws = chars.map((ch) => c.measureText(ch).width + 10 * u);
      const totalW = ws.reduce((a, b) => a + b, 0);
      let cx = st.cx - totalW / 2;

      c.save();
      c.globalAlpha = outA;

      chars.forEach((ch, i) => {
        const lt = t - i * (2 / 30); // 2-frame stagger at 30fps
        if (lt >= 0) {
          const pop = lt < 0.28 ? backOut(lt / 0.28, 2.8) : 1;
          const wig = Math.sin(t * 7.5 + i * 1.1) * 0.055 * ss(lt, 0.24, 0.45);
          const bob = Math.sin(t * 5.2 + i * 0.9) * 8 * u * ss(lt, 0.24, 0.45);
          const baseTilt = ((i % 2 === 0 ? -1 : 1) * (4 + hash(i, 7) * 5) * Math.PI) / 180;
          const chCol = i % 2 === 0 ? params.colorA : params.colorB;

          c.save();
          c.translate(cx + ws[i] / 2, st.cy + bob + (1 - clamp(lt / 0.16)) * 55 * u);
          c.rotate(baseTilt + wig);
          c.scale(pop, pop);
          c.font = font;
          c.textAlign = 'center';
          c.textBaseline = 'middle';
          c.lineJoin = 'round';

          c.strokeStyle = params.strokeColor;
          c.lineWidth = size * 0.26;
          c.strokeText(ch, 5 * u, 7 * u);
          c.strokeStyle = '#ffffff';
          c.lineWidth = size * 0.23;
          c.strokeText(ch, 0, 0);
          c.strokeStyle = params.strokeColor;
          c.lineWidth = size * 0.1;
          c.strokeText(ch, 0, 0);
          c.fillStyle = chCol;
          c.fillText(ch, 0, 0);
          c.restore();
        }
        cx += ws[i];
      });

      // Corner reactive decoration
      const decoP = backOut(seg(t, 0.28, 0.56), 2.4);
      if (decoP > 0) {
        const dx = st.cx + totalW / 2 + 26 * u;
        const dy = st.cy - size * 0.52;
        c.save();
        c.translate(dx, dy);
        c.scale(decoP, decoP);
        if (params.deco === 'question') {
          c.rotate(0.18 + Math.sin(t * 9) * 0.08);
          c.font = fontSpec('sans', 86 * u, '900');
          c.textAlign = 'center';
          c.textBaseline = 'middle';
          c.lineJoin = 'round';
          c.strokeStyle = '#ffffff';
          c.lineWidth = 14 * u;
          c.strokeText('?', 0, 0);
          c.fillStyle = '#3df5ff';
          c.fillText('?', 0, 0);
        } else if (params.deco === 'sweat') {
          c.translate(0, (Math.sin(t * 5) * 0.5 + 0.5) * 18 * u);
          c.fillStyle = '#6bd4ff';
          c.strokeStyle = '#ffffff';
          c.lineWidth = 5 * u;
          c.beginPath();
          c.moveTo(0, -34 * u);
          c.bezierCurveTo(28 * u, 2 * u, 24 * u, 30 * u, 0, 30 * u);
          c.bezierCurveTo(-24 * u, 30 * u, -28 * u, 2 * u, 0, -34 * u);
          c.fill();
          c.stroke();
        } else {
          const sr = 28 * u * (0.88 + 0.16 * Math.sin(t * 10));
          c.fillStyle = '#ffffff';
          c.beginPath();
          for (let k = 0; k < 8; k++) {
            const a = (k * Math.PI) / 4;
            const d = k % 2 === 0 ? sr : sr * 0.3;
            k === 0 ? c.moveTo(Math.cos(a) * d, Math.sin(a) * d) : c.lineTo(Math.cos(a) * d, Math.sin(a) * d);
          }
          c.closePath();
          c.fill();
        }
        c.restore();
      }
      c.restore();
    },
  },

  // 15. 逐笔手写钢笔花字
  {
    id: 'typo.hand-lettering',
    track: 'code',
    category: 'typography',
    name: '逐笔手写钢笔花字',
    nameEn: 'Hand-Lettering Nib Write-On',
    description: '模拟蘸水钢笔顺畅笔锋揭开字迹 + 基线自然手写起伏 + 尾端挥洒花体下划线',
    tags: ['花字', '手写', '钢笔', '笔锋', '人文', '透明叠层'],
    source: { type: 'inspired', origin: 'anidoodle (Apache-2.0 概念启发 · 独立重写)', ref: 'engine/src/canvas-core/lettering.ts' },
    defaultDuration: 3.0,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'text', label: '手写文案', type: 'text', default: '一笔写下灵感' },
      { key: 'subtext', label: '落款小字', type: 'text', default: 'HAND-INKED SCRIPT' },
      { key: 'inkColor', label: '墨水色', type: 'color', default: '#f5efe1' },
      { key: 'accentColor', label: '下划花饰色', type: 'color', default: '#e5a93c' },
      { key: 'slant', label: '斜体倾角', type: 'number', default: -0.14, min: -0.3, max: 0.1, step: 0.02 },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitAlpha(t, duration, 0.35);
      if (outA <= 0.001) return;

      const chars = Array.from(params.text || '灵感');
      const maxW = width - st.safeX * 2.2;
      const fit = fitText(c, params.text, maxW * 0.86, (st.isPortrait ? 94 : 114) * u, 'serif', { weight: '600', maxLines: 1 });
      const size = fit.size;
      const font = fontSpec('serif', size, '600');
      c.font = font;
      const ws = chars.map((ch) => c.measureText(ch).width + 6 * u);
      const totalW = ws.reduce((a, b) => a + b, 0);
      const writeP = cubicInOut(seg(t, 0.08, 1.45));
      const revealX = st.cx - totalW / 2 - 20 * u + (totalW + 40 * u) * writeP;

      c.save();
      c.globalAlpha = outA;

      // Clipped write-on reveal with natural soft nib slant
      c.save();
      c.beginPath();
      c.moveTo(st.cx - totalW / 2 - 40 * u, 0);
      c.lineTo(revealX + 26 * u, 0);
      c.lineTo(revealX - 26 * u, height);
      c.lineTo(st.cx - totalW / 2 - 40 * u, height);
      c.closePath();
      c.clip();

      let cx = st.cx - totalW / 2;
      chars.forEach((ch, i) => {
        const yOff = Math.sin(i * 1.4 + 0.5) * 7 * u;
        const rot = (hash(i, 31) - 0.5) * 0.06;
        const pressure = 0.85 + 0.15 * Math.sin(i * 2.1);
        c.save();
        c.translate(cx + ws[i] / 2, st.cy - 18 * u + yOff);
        c.transform(1, 0, params.slant, pressure, 0, 0);
        c.rotate(rot);
        c.font = font;
        c.textAlign = 'center';
        c.textBaseline = 'middle';
        c.shadowColor = 'rgba(0,0,0,0.45)';
        c.shadowBlur = 14 * u;
        c.shadowOffsetY = 5 * u;
        c.fillStyle = params.inkColor;
        c.fillText(ch, 0, 0);
        c.restore();
        cx += ws[i];
      });
      c.restore();

      // Travelling nib glow tip during write-on
      if (writeP > 0.02 && writeP < 0.99) {
        drawGlow(c, revealX, st.cy - 12 * u, 36 * u, params.accentColor, 0.72, true);
      }

      // Expressive pointed-pen swash flourish beneath text (varying downward thickness)
      const swP = cubicOut(seg(t, 1.1, 1.85));
      if (swP > 0) {
        const pts = [];
        const steps = 40;
        for (let i = 0; i <= steps; i++) {
          const k = i / steps;
          if (k > swP) break;
          const x = lerp(st.cx + totalW * 0.44, st.cx - totalW * 0.46, k);
          const y = st.cy + size * 0.58 + Math.sin(k * Math.PI * 1.4) * 18 * u;
          const w = (1.5 + 8.5 * Math.sin(k * Math.PI) * Math.max(0.2, Math.cos(k * 2.2) * 0.5 + 0.5)) * u;
          pts.push([x, y, w]);
        }
        c.fillStyle = params.accentColor;
        c.beginPath();
        pts.forEach(([x, y, w], i) => (i === 0 ? c.moveTo(x, y - w / 2) : c.lineTo(x, y - w / 2)));
        for (let i = pts.length - 1; i >= 0; i--) c.lineTo(pts[i][0], pts[i][1] + pts[i][2] / 2);
        c.closePath();
        c.fill();
      }

      if (params.subtext) {
        const sp = ss(t, 1.45, 2.05);
        c.save();
        c.globalAlpha = sp * 0.78 * outA;
        drawTrackedText(c, params.subtext, st.cx, st.cy + size * 0.98, {
          font: fontSpec('mono', 22 * u, '500'),
          fill: params.inkColor,
          track: 6 * u,
        });
        c.restore();
      }
      c.restore();
    },
  },

  // 16. 复古默片字幕卡
  {
    id: 'typo.silent-intertitle',
    track: 'code',
    category: 'typography',
    name: '复古默片字幕卡',
    nameEn: 'Silent Film Intertitle Card',
    description: '双线花饰古典边框 + 24fps 银盐闪烁微抖 + 衬线排版，适合复古叙事与章回过场',
    tags: ['花字', '默片', '复古', '边框', '衬线', '透明叠层'],
    source: { type: 'inspired', origin: 'lemo-opuscar (MIT 代码概念启发 · 独立重写)', ref: 'styles/silent-film/demo/film.js' },
    defaultDuration: 3.2,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'text', label: '主台词', type: 'text', default: '“风起之时，故事才刚开始。”' },
      { key: 'act', label: '幕次标注', type: 'text', default: 'ACT I · 第一幕' },
      { key: 'inkColor', label: '字与框色', type: 'color', default: '#f1e6cf' },
      { key: 'fillCard', label: '自带炭黑底卡', type: 'boolean', default: true },
      { key: 'flicker', label: '胶片闪烁', type: 'number', default: 0.14, min: 0, max: 0.35, step: 0.02 },
    ],
    render({ ctx: c, width, height, t, duration, transparent, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const fq = Math.floor(t * 24);
      const r = rng(fq * 41 + 7);
      const env = ss(t, 0, 0.35) * (1 - ss(t, Math.max(0, duration - 0.38), duration));
      if (env <= 0.001) return;

      const flick = 1 - r() * params.flicker;
      const weaveX = (r() - 0.5) * 2.5 * u;
      const weaveY = (r() - 0.5) * 2.5 * u;

      c.save();
      c.globalAlpha = env * flick;
      c.translate(weaveX, weaveY);

      const cw = Math.min(width - st.safeX * 1.4, 1340 * u);
      const ch = Math.min(height - st.safeY * 1.6, 760 * u);
      const x0 = st.cx - cw / 2;
      const y0 = st.cy - ch / 2;

      if (params.fillCard && !transparent) {
        c.fillStyle = '#0f0e0c';
        c.fillRect(x0 - 30 * u, y0 - 30 * u, cw + 60 * u, ch + 60 * u);
      } else if (transparent) {
        c.fillStyle = 'rgba(15, 14, 12, 0.72)';
        roundRectPath(c, x0, y0, cw, ch, 8 * u);
        c.fill();
      }

      // Double ornamental deco borders
      c.strokeStyle = params.inkColor;
      c.lineWidth = 4 * u;
      c.strokeRect(x0, y0, cw, ch);
      c.lineWidth = 1.8 * u;
      c.strokeRect(x0 + 18 * u, y0 + 18 * u, cw - 36 * u, ch - 36 * u);

      // Corner ornaments
      const co = 36 * u;
      [[x0 + 18 * u, y0 + 18 * u, 1, 1], [x0 + cw - 18 * u, y0 + 18 * u, -1, 1], [x0 + 18 * u, y0 + ch - 18 * u, 1, -1], [x0 + cw - 18 * u, y0 + ch - 18 * u, -1, -1]].forEach(([px, py, sx, sy]) => {
        c.strokeStyle = params.inkColor;
        c.lineWidth = 2.5 * u;
        c.strokeRect(sx > 0 ? px : px - co, sy > 0 ? py : py - co, co, co);
        c.fillStyle = params.inkColor;
        c.beginPath();
        c.arc(px + sx * co * 0.5, py + sy * co * 0.5, 5 * u, 0, Math.PI * 2);
        c.fill();
      });

      if (params.act) {
        drawTrackedText(c, params.act, st.cx, y0 + 104 * u, {
          font: fontSpec('serif', 28 * u, '600'),
          fill: rgba(params.inkColor, 0.85),
          track: 8 * u,
        });
      }

      const fit = fitText(c, params.text, cw - 150 * u, 58 * u, 'serif', { weight: '600', maxLines: 2 });
      const lh = fit.size * 1.48;
      const topY = st.cy - ((fit.lines.length - 1) * lh) / 2 + 12 * u;
      c.font = fit.font;
      c.fillStyle = params.inkColor;
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      fit.lines.forEach((line, i) => c.fillText(line, st.cx, topY + i * lh));

      // Subtle vertical dust scratch
      if (r() < 0.45) {
        const sx = x0 + r() * cw;
        c.strokeStyle = rgba(params.inkColor, 0.22);
        c.lineWidth = 1.4 * u;
        c.beginPath();
        c.moveTo(sx, y0);
        c.lineTo(sx + (r() - 0.5) * 8 * u, y0 + ch);
        c.stroke();
      }
      c.restore();
    },
  },

  // 17. 谍战几何片头花字
  {
    id: 'typo.spy-title',
    track: 'code',
    category: 'typography',
    name: '谍战几何片头花字',
    nameEn: 'Spy Thriller Cut-Shape Title',
    description: '高反差双色斜切色块劈开滑入 + 粗体大字紧随节拍落位，冷冽复古谍战质感',
    tags: ['花字', '谍战', '片头', '几何', '双色', '透明叠层'],
    source: { type: 'inspired', origin: 'lemo-opuscar (MIT 代码概念启发 · 独立重写)', ref: 'styles/spy-titles/demo/film.js' },
    defaultDuration: 2.6,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'kicker', label: '顶行小字', type: 'text', default: 'CASE FILE · 042' },
      { key: 'text', label: '主片名', type: 'text', default: '代号：破晓' },
      { key: 'accentColor', label: '主撞色', type: 'color', default: '#d1362a' },
      { key: 'paperColor', label: '主字色', type: 'color', default: '#f4efe2' },
    ],
    render({ ctx: c, width, height, t, duration, params }) {
      const st = resolveStage(undefined, width, height);
      const u = st.u;
      const outA = exitAlpha(t, duration, 0.24);
      if (outA <= 0.001) return;

      const splitP = expoOut(seg(t, 0.04, 0.44));
      const slideP = expoOut(seg(t, 0.16, 0.58));

      c.save();
      c.globalAlpha = outA;

      // Diagonal crimson & charcoal blade blocks slicing behind title
      const bw = Math.min(width * 0.84, 1180 * u);
      const bh = 250 * u;
      const skew = 72 * u;

      c.save();
      c.translate(st.cx, st.cy);
      // Lower shadow blade
      c.fillStyle = '#121316';
      const offA = (1 - splitP) * -width * 0.65;
      c.beginPath();
      c.moveTo(-bw / 2 + offA + skew, -bh / 2 + 16 * u);
      c.lineTo(bw / 2 + offA + skew, -bh / 2 + 16 * u);
      c.lineTo(bw / 2 + offA - skew, bh / 2 + 16 * u);
      c.lineTo(-bw / 2 + offA - skew, bh / 2 + 16 * u);
      c.closePath();
      c.fill();

      // Main crimson slash bar
      c.fillStyle = params.accentColor;
      const offB = (1 - splitP) * width * 0.65;
      c.beginPath();
      c.moveTo(-bw * 0.46 + offB + skew * 0.85, -bh * 0.42);
      c.lineTo(bw * 0.48 + offB + skew * 0.85, -bh * 0.42);
      c.lineTo(bw * 0.48 + offB - skew * 0.85, bh * 0.42);
      c.lineTo(-bw * 0.46 + offB - skew * 0.85, bh * 0.42);
      c.closePath();
      c.fill();

      // Keyhole minimalist spy emblem on left
      c.fillStyle = '#121316';
      const kx = -bw * 0.34;
      c.beginPath();
      c.arc(kx, -14 * u, 28 * u, 0, Math.PI * 2);
      c.fill();
      c.beginPath();
      c.moveTo(kx - 14 * u, 2 * u);
      c.lineTo(kx + 14 * u, 2 * u);
      c.lineTo(kx + 24 * u, 54 * u);
      c.lineTo(kx - 24 * u, 54 * u);
      c.closePath();
      c.fill();

      // Bold kinetic headline sliding along blade angle
      const fit = fitText(c, params.text, bw * 0.68, (st.isPortrait ? 92 : 108) * u, 'sans', { weight: '900', maxLines: 1 });
      c.save();
      c.beginPath();
      c.rect(-bw * 0.24, -bh * 0.55, bw * 0.85, bh * 1.1);
      c.clip();
      c.font = fit.font;
      c.textAlign = 'left';
      c.textBaseline = 'middle';
      c.fillStyle = params.paperColor;
      c.fillText(fit.lines[0], -bw * 0.22 + (1 - slideP) * 320 * u, 4 * u);
      c.restore();

      // Kicker strip on upper-left edge
      if (params.kicker) {
        const kp = expoOut(seg(t, 0.28, 0.66));
        c.save();
        c.globalAlpha = kp * outA;
        drawTrackedText(c, params.kicker, -bw * 0.22, -bh * 0.58, {
          font: fontSpec('mono', 22 * u, '700'),
          fill: params.paperColor,
          track: 6 * u,
          align: 'left',
        });
        c.restore();
      }

      c.restore();
      c.restore();
    },
  },
];
