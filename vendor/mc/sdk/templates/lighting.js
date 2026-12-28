/**
 * erDuo-MotionCraft (MotionCraft Templates) — Lighting & Atmosphere Overlays (15 executable templates, prefix: light.*).
 * Copyright (c) 2026 耳朵Kerber — MIT License.
 * Contains original and independently re-implemented Canvas2D templates referencing ideas from
 * huashu-art-motion (MIT), vibe-knowledge-film (MIT), mg-styles-15 (MIT), and lemo-opuscar (MIT code ideas only).
 * See THIRD_PARTY_NOTICES.md and LICENSES/.
 * All templates support both compositing over sceneA (transparent: false) and standalone alpha overlay export (transparent: true).
 */

import { clamp, lerp, seg, ss, rgba, rng, hash } from '../core/math.js';
import { sineInOut } from '../core/easing.js';
import { resolveStage, fontSpec } from '../core/stage.js';
import { drawGlow, drawVignette, grainTile, scratch } from '../core/canvas.js';

function maybeDrawBase(c, width, height, sceneA, transparent) {
  if (!transparent && sceneA) {
    c.drawImage(sceneA, 0, 0, width, height);
  }
}

export const LIGHTING_TEMPLATES = [
  // 1. 丁达尔斜射体积光束 + 浮尘
  {
    id: 'light.tyndall-godrays',
    track: 'code',
    category: 'lighting',
    name: '丁达尔斜射体积光束',
    nameEn: 'Tyndall Volumetric Sunbeams',
    description: '高窗斜射多束柔和体积光 + 光柱内浮尘微粒慢漂，瞬间拉满电影呼吸感',
    tags: ['灯光', '丁达尔', '体积光', '光束', '浮尘', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 4.0,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'color', label: '光线色温', type: 'color', default: '#ffe1a1' },
      { key: 'intensity', label: '光束强度', type: 'number', default: 0.72, min: 0.2, max: 1.2, step: 0.05 },
      { key: 'beams', label: '光束数量', type: 'number', default: 6, min: 3, max: 10, step: 1 },
      { key: 'angle', label: '入射角度', type: 'number', default: 32, min: 15, max: 60, step: 1 },
      { key: 'dust', label: '浮尘微粒', type: 'boolean', default: true },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      maybeDrawBase(c, W, H, sceneA, transparent);
      const st = resolveStage(undefined, W, H);
      const u = st.u;
      const ox = W * 0.12;
      const oy = -H * 0.14;
      const rad = (params.angle * Math.PI) / 180;
      const len = Math.hypot(W, H) * 1.4;

      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'lighter';
      const r = rng(42);

      for (let i = 0; i < params.beams; i++) {
        const a = rad + (i / Math.max(1, params.beams - 1)) * 0.62 + Math.sin(t * 0.45 + i * 1.3) * 0.018;
        const spread = 0.04 + r() * 0.055;
        const sway = 0.75 + 0.25 * Math.sin(t * (0.6 + r() * 0.5) + i * 2.1);
        const alpha = (0.14 + r() * 0.12) * params.intensity * sway;

        const ex = ox + Math.cos(a) * len;
        const ey = oy + Math.sin(a) * len;
        const g = c.createLinearGradient(ox, oy, ex, ey);
        g.addColorStop(0, rgba('#fff7e0', alpha * 1.35));
        g.addColorStop(0.35, rgba(params.color, alpha));
        g.addColorStop(0.82, rgba(params.color, alpha * 0.22));
        g.addColorStop(1, rgba(params.color, 0));

        c.fillStyle = g;
        c.beginPath();
        c.moveTo(ox, oy);
        c.lineTo(ox + Math.cos(a - spread) * len, oy + Math.sin(a - spread) * len);
        c.lineTo(ox + Math.cos(a + spread) * len, oy + Math.sin(a + spread) * len);
        c.closePath();
        c.fill();
      }

      // Source glow corner
      drawGlow(c, W * 0.14, H * 0.02, Math.max(W, H) * 0.36, params.color, 0.38 * params.intensity, !transparent);

      // Motes floating inside illuminated zone
      if (params.dust) {
        const dr = rng(707);
        for (let i = 0; i < 42; i++) {
          const dist = dr() * len * 0.72 + 120 * u;
          const a = rad + dr() * 0.62;
          const driftX = Math.sin(t * (0.5 + dr() * 0.6) + i) * 28 * u;
          const driftY = Math.cos(t * (0.4 + dr() * 0.5) + i * 1.5) * 24 * u - ((t * 18) % 120) * u;
          const px = ox + Math.cos(a) * dist + driftX;
          const py = oy + Math.sin(a) * dist + driftY;
          if (px < 0 || px > W || py < 0 || py > H) continue;
          const twinkle = 0.4 + 0.6 * Math.sin(t * 2.2 + i * 1.9);
          c.fillStyle = rgba('#fff6de', 0.48 * twinkle * params.intensity);
          c.beginPath();
          c.arc(px, py, (1.8 + dr() * 3.8) * u, 0, Math.PI * 2);
          c.fill();
        }
      }

      c.restore();
    },
  },

  // 2. 舞台追踪聚光灯
  {
    id: 'light.stage-spotlight',
    track: 'code',
    category: 'lighting',
    name: '舞台追踪聚光灯',
    nameEn: 'Stage Follow Spotlight',
    description: '压暗周围环境并投射柔和锥形聚光灯与地面椭圆光斑，支持自动左右缓摆追踪',
    tags: ['灯光', '聚光灯', '舞台', '焦点', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 3.6,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'color', label: '灯色', type: 'color', default: '#fff2cc' },
      { key: 'coneWidth', label: '光锥宽度', type: 'number', default: 0.28, min: 0.14, max: 0.48, step: 0.02 },
      { key: 'darkness', label: '压暗强度', type: 'number', default: 0.62, min: 0.1, max: 0.88, step: 0.04 },
      { key: 'swing', label: '缓摆幅度', type: 'number', default: 0.18, min: 0, max: 0.35, step: 0.02 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      maybeDrawBase(c, W, H, sceneA, transparent);
      const sx = W * (0.5 + Math.sin(t * 1.15) * params.swing);
      const sy = -H * 0.06;
      const fx = W * (0.5 + Math.sin(t * 1.15 - 0.12) * params.swing);
      const fy = H * 0.82;
      const hw = W * params.coneWidth;

      // Dark surround mask with soft spotlight cutout
      const mask = scratch('spot_mask', W, H);
      const mg = mask.getContext('2d');
      mg.fillStyle = rgba('#06070a', params.darkness);
      mg.fillRect(0, 0, W, H);
      mg.globalCompositeOperation = 'destination-out';
      const cut = mg.createRadialGradient(fx, H * 0.56, hw * 0.22, fx, H * 0.56, hw * 1.45);
      cut.addColorStop(0, 'rgba(0,0,0,1)');
      cut.addColorStop(0.55, 'rgba(0,0,0,0.85)');
      cut.addColorStop(1, 'rgba(0,0,0,0)');
      mg.fillStyle = cut;
      mg.fillRect(0, 0, W, H);
      c.drawImage(mask, 0, 0);

      // Visible volumetric light cone
      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'lighter';
      const cg = c.createLinearGradient(sx, sy, fx, fy + H * 0.1);
      cg.addColorStop(0, rgba('#ffffff', 0.42));
      cg.addColorStop(0.5, rgba(params.color, 0.2));
      cg.addColorStop(1, rgba(params.color, 0.04));
      c.fillStyle = cg;
      c.beginPath();
      c.moveTo(sx - W * 0.04, sy);
      c.lineTo(sx + W * 0.04, sy);
      c.lineTo(fx + hw, fy + H * 0.1);
      c.lineTo(fx - hw, fy + H * 0.1);
      c.closePath();
      c.fill();

      // Floor elliptic light pool
      c.save();
      c.translate(fx, fy);
      c.scale(1, 0.26);
      drawGlow(c, 0, 0, hw * 0.92, params.color, 0.58, !transparent);
      c.restore();
      c.restore();
    },
  },

  // 3. 电影变形宽银幕光晕
  {
    id: 'light.anamorphic-flare',
    track: 'code',
    category: 'lighting',
    name: '电影变形宽银幕光晕',
    nameEn: 'Anamorphic Lens Flare',
    description: '太阳光核 + 慢旋星芒 + 横向拉丝光带 + 沿光轴分布的六边形鬼影光斑',
    tags: ['灯光', '光晕', '宽银幕', '镜头感', '炫光', '透明叠层'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/post.js (P.lensFlare)' },
    defaultDuration: 3.5,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'color', label: '主光晕色', type: 'color', default: '#9be0ff' },
      { key: 'coreColor', label: '核心暖色', type: 'color', default: '#fff3cf' },
      { key: 'intensity', label: '强度', type: 'number', default: 1.0, min: 0.3, max: 1.5, step: 0.05 },
      { key: 'streakWidth', label: '横丝长度', type: 'number', default: 0.72, min: 0.3, max: 1.0, step: 0.04 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      maybeDrawBase(c, W, H, sceneA, transparent);
      const st = resolveStage(undefined, W, H);
      const u = st.u;
      const sx = W * (0.28 + 0.14 * Math.sin(t * 0.65));
      const sy = H * (0.28 + 0.05 * Math.cos(t * 0.5));
      const cx = W / 2;
      const cy = H / 2;

      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'lighter';
      const k = params.intensity;

      // Core solar bloom
      drawGlow(c, sx, sy, 240 * u, params.coreColor, 0.78 * k, !transparent);

      // Rotating starburst rays
      for (let i = 0; i < 12; i++) {
        const a = (i / 12) * Math.PI * 2 + t * 0.22;
        const len = (i % 2 === 0 ? 220 : 120) * u * (0.9 + 0.1 * Math.sin(t * 4 + i));
        c.strokeStyle = rgba('#fffaf0', 0.34 * k);
        c.lineWidth = 3 * u;
        c.beginPath();
        c.moveTo(sx, sy);
        c.lineTo(sx + Math.cos(a) * len, sy + Math.sin(a) * len);
        c.stroke();
      }

      // Horizontal anamorphic streak
      const streak = W * params.streakWidth;
      const hz = c.createLinearGradient(sx - streak / 2, sy, sx + streak / 2, sy);
      hz.addColorStop(0, rgba(params.color, 0));
      hz.addColorStop(0.35, rgba(params.color, 0.28 * k));
      hz.addColorStop(0.5, rgba('#ffffff', 0.72 * k));
      hz.addColorStop(0.65, rgba(params.color, 0.28 * k));
      hz.addColorStop(1, rgba(params.color, 0));
      c.fillStyle = hz;
      c.fillRect(sx - streak / 2, sy - 6 * u, streak, 12 * u);
      c.fillRect(sx - streak * 0.35, sy - 2 * u, streak * 0.7, 4 * u);

      // Hexagonal bokeh ghosts along optical axis
      const ghosts = [
        [0.42, 34, params.color, 0.16],
        [0.78, 20, '#ffca8c', 0.22],
        [1.22, 60, params.color, 0.12],
        [1.58, 28, '#ffc8a8', 0.18],
        [1.92, 88, params.color, 0.08],
      ];
      ghosts.forEach(([ratio, rad, col, alpha]) => {
        const gx = sx + (cx - sx) * ratio;
        const gy = sy + (cy - sy) * ratio;
        const r = rad * u;
        c.fillStyle = rgba(col, alpha * k);
        c.strokeStyle = rgba(col, alpha * 1.4 * k);
        c.lineWidth = 1.5 * u;
        c.beginPath();
        for (let i = 0; i < 6; i++) {
          const aa = (i / 6) * Math.PI * 2 + 0.3;
          i === 0 ? c.moveTo(gx + Math.cos(aa) * r, gy + Math.sin(aa) * r) : c.lineTo(gx + Math.cos(aa) * r, gy + Math.sin(aa) * r);
        }
        c.closePath();
        c.fill();
        c.stroke();
      });

      c.restore();
    },
  },

  // 4. 双色边缘轮廓氛围光
  {
    id: 'light.neon-rim-duotone',
    track: 'code',
    category: 'lighting',
    name: '双色边缘轮廓氛围光',
    nameEn: 'Teal & Amber Duotone Rim',
    description: '左右冷暖双色柔光包边，打造经典电影青橙撞色层次，支持呼吸脉冲',
    tags: ['灯光', '青橙', '双色光', '轮廓光', '赛博', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 3.6,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'leftColor', label: '左侧冷光', type: 'color', default: '#2ce0e8' },
      { key: 'rightColor', label: '右侧暖光', type: 'color', default: '#ff8a3d' },
      { key: 'intensity', label: '轮廓强度', type: 'number', default: 0.72, min: 0.2, max: 1.2, step: 0.05 },
      { key: 'pulse', label: '呼吸频率', type: 'number', default: 1.0, min: 0, max: 3.0, step: 0.2 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      maybeDrawBase(c, W, H, sceneA, transparent);
      const breathe = 0.85 + 0.15 * Math.sin(t * 2.2 * params.pulse);
      const k = params.intensity * breathe;

      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'screen';

      const gl = c.createLinearGradient(0, 0, W * 0.55, 0);
      gl.addColorStop(0, rgba(params.leftColor, 0.56 * k));
      gl.addColorStop(0.5, rgba(params.leftColor, 0.16 * k));
      gl.addColorStop(1, rgba(params.leftColor, 0));
      c.fillStyle = gl;
      c.fillRect(0, 0, W * 0.6, H);

      const gr = c.createLinearGradient(W, 0, W * 0.45, 0);
      gr.addColorStop(0, rgba(params.rightColor, 0.56 * k));
      gr.addColorStop(0.5, rgba(params.rightColor, 0.16 * k));
      gr.addColorStop(1, rgba(params.rightColor, 0));
      c.fillStyle = gr;
      c.fillRect(W * 0.4, 0, W * 0.6, H);

      drawGlow(c, 0, H * 0.35, Math.min(W, H) * 0.65, params.leftColor, 0.3 * k, !transparent);
      drawGlow(c, W, H * 0.65, Math.min(W, H) * 0.65, params.rightColor, 0.3 * k, !transparent);

      c.restore();
    },
  },

  // 5. 鎏金暗场顶光与地面暖反射
  {
    id: 'light.gilt-warm-pool',
    track: 'code',
    category: 'lighting',
    name: '鎏金暗场顶光池',
    nameEn: 'Gilt Warm Studio Pool',
    description: '顶部柔和聚光光池 + 底部暖棕地面漫反射 + 电影暗角，Vibe 知识短片标志气氛',
    tags: ['灯光', '鎏金', '暗场', '知识短片', '高级感', '透明叠层'],
    source: { type: 'adapted', origin: 'vibe-knowledge-film (MIT)', ref: 'engine/vk.js (BG.gilt)' },
    defaultDuration: 4.0,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'poolColor', label: '顶光池色', type: 'color', default: '#f4d58d' },
      { key: 'floorColor', label: '地面反光色', type: 'color', default: '#8c4b22' },
      { key: 'intensity', label: '光池亮度', type: 'number', default: 0.78, min: 0.2, max: 1.2, step: 0.04 },
      { key: 'vignette', label: '暗角强度', type: 'number', default: 0.56, min: 0, max: 0.85, step: 0.04 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      maybeDrawBase(c, W, H, sceneA, transparent);
      const sway = Math.sin(t * 0.8) * 0.04;

      if (params.vignette > 0) {
        drawVignette(c, W, H, params.vignette, '8,5,3');
      }

      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'screen';

      // Top light pool
      const gp = c.createRadialGradient(W * (0.5 + sway), H * 0.24, 0, W * (0.5 + sway), H * 0.24, Math.max(W, H) * 0.55);
      gp.addColorStop(0, rgba(params.poolColor, 0.34 * params.intensity));
      gp.addColorStop(0.45, rgba(params.poolColor, 0.14 * params.intensity));
      gp.addColorStop(1, rgba(params.poolColor, 0));
      c.fillStyle = gp;
      c.fillRect(0, 0, W, H);

      // Warm floor bounce
      const gf = c.createRadialGradient(W * 0.5, H * 1.04, 0, W * 0.5, H * 1.04, W * 0.58);
      gf.addColorStop(0, rgba(params.floorColor, 0.58 * params.intensity));
      gf.addColorStop(0.5, rgba(params.floorColor, 0.2 * params.intensity));
      gf.addColorStop(1, rgba(params.floorColor, 0));
      c.fillStyle = gf;
      c.fillRect(0, 0, W, H);

      c.restore();
    },
  },

  // 6. 百叶窗午后光影条纹
  {
    id: 'light.venetian-blinds',
    track: 'code',
    category: 'lighting',
    name: '百叶窗午后光影条纹',
    nameEn: 'Venetian Blinds Shadow Slats',
    description: '倾斜百叶窗条纹阴影缓慢位移，瞬间营造午后书房、悬疑访谈与回忆叙事氛围',
    tags: ['灯光', '百叶窗', '光影', '午后', '悬疑', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 4.0,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'slats', label: '条纹数量', type: 'number', default: 11, min: 5, max: 20, step: 1 },
      { key: 'angle', label: '倾斜角度', type: 'number', default: -22, min: -45, max: 45, step: 1 },
      { key: 'shadowAlpha', label: '阴影浓度', type: 'number', default: 0.52, min: 0.15, max: 0.85, step: 0.05 },
      { key: 'warmColor', label: '暖日光色', type: 'color', default: '#ffd996' },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      maybeDrawBase(c, W, H, sceneA, transparent);
      const diag = Math.hypot(W, H) * 1.3;
      const pitch = diag / params.slats;
      const drift = (t * 16) % pitch;

      c.save();
      c.translate(W / 2, H / 2);
      c.rotate((params.angle * Math.PI) / 180);

      for (let y = -diag / 2 - pitch; y < diag / 2 + pitch; y += pitch) {
        const sy = y + drift;
        // Soft shadow bar
        const sg = c.createLinearGradient(0, sy, 0, sy + pitch * 0.52);
        sg.addColorStop(0, rgba('#080604', 0));
        sg.addColorStop(0.2, rgba('#080604', params.shadowAlpha));
        sg.addColorStop(0.8, rgba('#080604', params.shadowAlpha));
        sg.addColorStop(1, rgba('#080604', 0));
        c.fillStyle = sg;
        c.fillRect(-diag / 2, sy, diag, pitch * 0.52);

        // Warm lit slit
        c.save();
        c.globalCompositeOperation = transparent ? 'source-over' : 'soft-light';
        c.fillStyle = rgba(params.warmColor, 0.24);
        c.fillRect(-diag / 2, sy + pitch * 0.54, diag, pitch * 0.36);
        c.restore();
      }
      c.restore();
    },
  },

  // 7. 黄金时刻胶片漏光
  {
    id: 'light.golden-hour-leak',
    track: 'code',
    category: 'lighting',
    name: '黄金时刻胶片漏光',
    nameEn: 'Golden Hour Light Leak',
    description: '边缘有机琥珀与绯红漏光斑缓慢起伏漂流，适合旅行 Vlog、人物抒情与回忆蒙太奇',
    tags: ['灯光', '漏光', '黄金时刻', '暖调', 'Vlog', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 3.8,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'primary', label: '主漏光色', type: 'color', default: '#ff9638' },
      { key: 'secondary', label: '副漏光色', type: 'color', default: '#e8482f' },
      { key: 'intensity', label: '漏光浓度', type: 'number', default: 0.78, min: 0.2, max: 1.2, step: 0.05 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      maybeDrawBase(c, W, H, sceneA, transparent);
      const wave1 = 0.55 + 0.45 * Math.sin(t * 1.4);
      const wave2 = 0.45 + 0.55 * Math.sin(t * 0.95 + 1.8);
      const maxR = Math.max(W, H);

      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'screen';
      drawGlow(c, W * (0.04 + 0.08 * Math.sin(t * 0.7)), H * (0.28 + 0.14 * Math.cos(t * 0.5)), maxR * 0.62, params.primary, 0.56 * params.intensity * wave1, !transparent);
      drawGlow(c, W * (0.95 - 0.06 * Math.cos(t * 0.6)), H * (0.82 - 0.1 * Math.sin(t * 0.8)), maxR * 0.54, params.secondary, 0.44 * params.intensity * wave2, !transparent);
      drawGlow(c, W * 0.35, H * 0.04, maxR * 0.42, '#ffe09e', 0.28 * params.intensity * wave2, !transparent);
      c.restore();
    },
  },

  // 8. 复古 35mm 胶片颗粒与暗角
  {
    id: 'light.film-halide-look',
    track: 'code',
    category: 'lighting',
    name: '复古 35mm 胶片颗粒与暗角',
    nameEn: '35mm Film Grain & Gate Look',
    description: '24fps 确定性胶片颗粒 + 跨格竖划痕 + 暖色曝光微闪 + 柔焦暗角',
    tags: ['灯光', '胶片', '颗粒', '复古', '划痕', '透明叠层'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/post.js (P.film) / lib/finish.js' },
    defaultDuration: 4.0,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'grain', label: '颗粒强度', type: 'number', default: 0.32, min: 0.05, max: 0.65, step: 0.03 },
      { key: 'scratches', label: '竖划痕数', type: 'number', default: 3, min: 0, max: 6, step: 1 },
      { key: 'warmth', label: '暖色曝光', type: 'number', default: 0.12, min: 0, max: 0.3, step: 0.02 },
      { key: 'vignette', label: '暗角强度', type: 'number', default: 0.52, min: 0, max: 0.85, step: 0.04 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      maybeDrawBase(c, W, H, sceneA, transparent);
      const fq = Math.floor(t * 24);
      const r = rng(fq * 7919 + 11);

      // Subtle warm exposure flicker
      if (params.warmth > 0) {
        c.fillStyle = rgba('#ffefd2', params.warmth * (0.55 + r() * 0.45));
        c.fillRect(0, 0, W, H);
      }

      // Film grain
      const tile = grainTile(fq % 3);
      const ox = Math.floor(r() * 256);
      const oy = Math.floor(r() * 256);
      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'overlay';
      c.globalAlpha = transparent ? params.grain * 0.55 : params.grain;
      c.fillStyle = c.createPattern(tile, 'repeat');
      c.translate(-ox, -oy);
      c.fillRect(ox, oy, W, H);
      c.restore();

      // Persistent vertical scratches
      const r6 = rng(Math.floor(t * 6) * 131 + 5);
      for (let i = 0; i < params.scratches; i++) {
        const x = r6() * W + (r() - 0.5) * 6;
        c.strokeStyle = r6() < 0.5 ? 'rgba(255,248,225,0.42)' : 'rgba(18,14,10,0.42)';
        c.lineWidth = 1 + r6() * 2;
        c.beginPath();
        c.moveTo(x, 0);
        c.lineTo(x + (r() - 0.5) * 10, H);
        c.stroke();
      }

      // Specks / dust hairs
      for (let i = 0; i < 12; i++) {
        c.fillStyle = r() < 0.6 ? 'rgba(20,16,12,0.58)' : 'rgba(255,250,235,0.65)';
        c.beginPath();
        c.arc(r() * W, r() * H, 1 + r() * 3, 0, Math.PI * 2);
        c.fill();
      }

      if (params.vignette > 0) drawVignette(c, W, H, params.vignette, '12,10,8');
    },
  },

  // 9. VHS 扫描线与监视器光
  {
    id: 'light.vhs-crt-glow',
    track: 'code',
    category: 'lighting',
    name: 'VHS 扫描线与监视器光',
    nameEn: 'VHS CRT Scanlines & OSD',
    description: '4px 水平扫描线 + 滚动跟踪噪声带 + REC/时间码 OSD，适合复古档案与监控视角',
    tags: ['灯光', 'VHS', '扫描线', '监视器', '复古', '透明叠层'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/post.js (P.vhs / P.scanlines)' },
    defaultDuration: 3.6,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'label', label: 'OSD 标签', type: 'text', default: 'REC ●' },
      { key: 'scanAlpha', label: '扫描线浓度', type: 'number', default: 0.28, min: 0.08, max: 0.55, step: 0.04 },
      { key: 'showOsd', label: '显示时间码', type: 'boolean', default: true },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      maybeDrawBase(c, W, H, sceneA, transparent);
      const st = resolveStage(undefined, W, H);
      const u = st.u;
      const f = Math.floor(t * 24);
      const r = rng(f * 31 + 3);

      // Horizontal CRT scanlines
      c.fillStyle = rgba('#000000', params.scanAlpha);
      for (let y = 0; y < H; y += 5) {
        c.fillRect(0, y, W, 2);
      }

      // Rolling tracking noise band
      const bandY = ((t * 360 + 180) % (H + 140)) - 70;
      const bandH = 68 * u;
      c.fillStyle = rgba('#d4efff', 0.1);
      c.fillRect(0, bandY, W, bandH);
      for (let i = 0; i < 48; i++) {
        c.fillStyle = rgba('#ffffff', 0.22 + r() * 0.4);
        c.fillRect(r() * W, bandY + r() * bandH, (24 + r() * 110) * u, 2);
      }

      // Optional camcorder OSD
      if (params.showOsd) {
        const blink = Math.floor(t * 2) % 2 === 0;
        c.save();
        c.font = fontSpec('mono', 34 * u, '700');
        c.fillStyle = '#f8f8f5';
        c.shadowColor = 'rgba(0,0,0,0.8)';
        c.shadowBlur = 8 * u;
        c.textAlign = 'left';
        c.textBaseline = 'top';
        if (blink) {
          c.fillStyle = '#ff4b3e';
          c.fillText(params.label, 54 * u, 50 * u);
        }
        c.fillStyle = '#f2f5f8';
        c.font = fontSpec('mono', 26 * u, '600');
        const sec = String(Math.floor(t) % 60).padStart(2, '0');
        const frm = String(Math.floor(t * 30) % 30).padStart(2, '0');
        c.textAlign = 'right';
        c.fillText(`00:00:${sec}:${frm}`, W - 54 * u, 54 * u);
        c.textAlign = 'left';
        c.textBaseline = 'bottom';
        c.fillText('SP · 24FPS · AUTO WB', 54 * u, H - 50 * u);
        c.restore();
      }

      drawVignette(c, W, H, 0.46, '5,8,10');
    },
  },

  // 10. 日系 Pro-Mist 柔焦泛光
  {
    id: 'light.dreamy-bloom-mist',
    track: 'code',
    category: 'lighting',
    name: '日系 Pro-Mist 柔焦泛光',
    nameEn: 'Pro-Mist Dreamy Bloom',
    description: '高光柔雾扩散 + 浅奶油天光晕染，柔化锐利数码感，适合日系清新与人物特写',
    tags: ['灯光', '柔焦', '泛光', '日系', '治愈', '透明叠层'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/post.js (P.bloom)' },
    defaultDuration: 3.5,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'bloomAlpha', label: '柔光强度', type: 'number', default: 0.42, min: 0.1, max: 0.8, step: 0.04 },
      { key: 'tintColor', label: '雾化色温', type: 'color', default: '#fff3de' },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      maybeDrawBase(c, W, H, sceneA, transparent);
      if (!transparent && sceneA) {
        const sw = Math.max(64, Math.round(W / 5));
        const sh = Math.max(64, Math.round(H / 5));
        const bl = scratch('promist_blur', sw, sh);
        const bg = bl.getContext('2d');
        bg.filter = 'blur(8px) brightness(1.18)';
        bg.drawImage(c.canvas, 0, 0, sw, sh);
        c.save();
        c.globalCompositeOperation = 'screen';
        c.globalAlpha = params.bloomAlpha;
        c.drawImage(bl, 0, 0, sw, sh, 0, 0, W, H);
        c.restore();
      }

      // Soft airy mist glow pads (visible even on transparent export)
      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'screen';
      const breathe = 0.85 + 0.15 * Math.sin(t * 0.9);
      drawGlow(c, W * 0.5, H * 0.16, Math.max(W, H) * 0.58, params.tintColor, 0.36 * params.bloomAlpha * breathe, !transparent);
      drawGlow(c, W * 0.82, H * 0.42, Math.max(W, H) * 0.42, '#ffe9d2', 0.24 * params.bloomAlpha, !transparent);
      c.restore();
    },
  },

  // 11. 雷暴闪电双脉冲打光
  {
    id: 'light.lightning-strobe',
    track: 'code',
    category: 'lighting',
    name: '雷暴闪电双脉冲打光',
    nameEn: 'Storm Lightning Double Flash',
    description: '高能分叉闪电弧 + 真实双脉冲瞬爆光影衰减，适合悬疑反转、天气灾害与卡点重音',
    tags: ['灯光', '闪电', '爆闪', '雷暴', '悬疑', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 2.2,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'color', label: '电光色', type: 'color', default: '#9ad8ff' },
      { key: 'intensity', label: '闪光峰值', type: 'number', default: 1.0, min: 0.4, max: 1.4, step: 0.1 },
    ],
    render({ ctx: c, width: W, height: H, p, sceneA, transparent, params }) {
      maybeDrawBase(c, W, H, sceneA, transparent);
      // Double flash envelope near p=0.22 and p=0.45
      const f1 = Math.exp(-Math.pow((p - 0.22) / 0.045, 2));
      const f2 = Math.exp(-Math.pow((p - 0.42) / 0.068, 2)) * 0.92;
      const flash = clamp(Math.max(f1, f2)) * params.intensity;

      if (flash > 0.02) {
        c.save();
        c.globalCompositeOperation = transparent ? 'source-over' : 'screen';
        c.fillStyle = rgba(params.color, flash * 0.52);
        c.fillRect(0, 0, W, H);
        c.restore();

        // Deterministic forked lightning bolt
        const r = rng(f1 > f2 ? 73 : 89);
        const pts = [[W * (0.46 + (r() - 0.5) * 0.2), 0]];
        const segs = 12;
        for (let i = 1; i <= segs; i++) {
          const prev = pts[i - 1];
          pts.push([prev[0] + (r() - 0.5) * W * 0.1, (H * 0.88 * i) / segs]);
        }

        const drawBolt = (path, lw, alpha) => {
          c.save();
          c.strokeStyle = rgba(params.color, alpha * 0.7);
          c.lineWidth = lw * 3.5;
          c.lineCap = 'round';
          c.lineJoin = 'round';
          c.beginPath();
          path.forEach(([x, y], i) => (i === 0 ? c.moveTo(x, y) : c.lineTo(x, y)));
          c.stroke();
          c.strokeStyle = rgba('#ffffff', alpha);
          c.lineWidth = lw;
          c.stroke();
          c.restore();
        };

        const u = Math.min(W, H) / 1080;
        drawBolt(pts, 6 * u, flash);
        // Side branch
        const mid = pts[4];
        const branch = [mid, [mid[0] + 90 * u, mid[1] + 95 * u], [mid[0] + 150 * u, mid[1] + 210 * u], [mid[0] + 205 * u, mid[1] + 275 * u]];
        drawBolt(branch, 3 * u, flash * 0.85);
      }
    },
  },

  // 12. 科幻激光扫描光幕
  {
    id: 'light.cyber-scanner-beam',
    track: 'code',
    category: 'lighting',
    name: '科幻激光扫描光幕',
    nameEn: 'Laser Grid Scanner Beam',
    description: '高亮度水平或垂直激光线往复扫过 + 柔和尾迹光带，适合科技解码与硬件特写',
    tags: ['灯光', '激光', '扫描', '科技', '透明叠层'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 3.0,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'color', label: '激光色', type: 'color', default: '#3df5ff' },
      { key: 'axis', label: '扫描方向', type: 'select', default: 'vertical', options: [{ label: '上下扫描', value: 'vertical' }, { label: '左右扫描', value: 'horizontal' }] },
      { key: 'intensity', label: '光束强度', type: 'number', default: 1.0, min: 0.4, max: 1.4, step: 0.05 },
    ],
    render({ ctx: c, width: W, height: H, t, duration, sceneA, transparent, params }) {
      maybeDrawBase(c, W, H, sceneA, transparent);
      const u = Math.min(W, H) / 1080;
      const cyc = (t / duration) * 2;
      const posP = cyc <= 1 ? sineInOut(cyc) : sineInOut(2 - cyc);
      const dir = cyc <= 1 ? 1 : -1;

      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'lighter';
      const trail = 150 * u;

      if (params.axis === 'vertical') {
        const y = lerp(H * 0.08, H * 0.92, posP);
        const tg = c.createLinearGradient(0, y - dir * trail, 0, y);
        tg.addColorStop(0, rgba(params.color, 0));
        tg.addColorStop(1, rgba(params.color, 0.36 * params.intensity));
        c.fillStyle = tg;
        c.fillRect(0, dir > 0 ? y - trail : y, W, trail);

        c.fillStyle = rgba(params.color, 0.55 * params.intensity);
        c.fillRect(0, y - 10 * u, W, 20 * u);
        c.fillStyle = rgba('#f2ffff', 0.96);
        c.fillRect(0, y - 2.5 * u, W, 5 * u);
      } else {
        const x = lerp(W * 0.08, W * 0.92, posP);
        const tg = c.createLinearGradient(x - dir * trail, 0, x, 0);
        tg.addColorStop(0, rgba(params.color, 0));
        tg.addColorStop(1, rgba(params.color, 0.36 * params.intensity));
        c.fillStyle = tg;
        c.fillRect(dir > 0 ? x - trail : x, 0, trail, H);

        c.fillStyle = rgba(params.color, 0.55 * params.intensity);
        c.fillRect(x - 10 * u, 0, 20 * u, H);
        c.fillStyle = rgba('#f2ffff', 0.96);
        c.fillRect(x - 2.5 * u, 0, 5 * u, H);
      }

      c.restore();
    },
  },

  // 13. 复古 80s 条纹落日透视网格
  {
    id: 'light.synthwave-sun-grid',
    track: 'code',
    category: 'lighting',
    name: '复古 80s 落日透视网格',
    nameEn: 'Synthwave Sun & Rolling Grid',
    description: '暖橙至朱红水平条纹落日 + 向前滚动透视发光网格 + 柔光地平线，克制无廉价紫雾',
    tags: ['灯光', 'Synthwave', '80s', '落日', '透视网格', '复古', '透明叠层'],
    source: { type: 'adapted', origin: 'mg-styles-15 (MIT)', ref: 'demos/10-synthwave' },
    defaultDuration: 4.0,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'sunTop', label: '落日高光色', type: 'color', default: '#ffd166' },
      { key: 'sunBottom', label: '落日赤红色', type: 'color', default: '#e63946' },
      { key: 'gridColor', label: '网格发光色', type: 'color', default: '#2ec4b6' },
      { key: 'speed', label: '网格推进速度', type: 'number', default: 1.0, min: 0.2, max: 2.5, step: 0.1 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      const u = Math.min(W, H) / 1080;
      const horizonY = H * 0.58;
      if (!transparent) {
        if (sceneA) {
          c.drawImage(sceneA, 0, 0, W, H);
          c.fillStyle = 'rgba(12, 10, 14, 0.62)';
          c.fillRect(0, 0, W, H);
        } else {
          const bg = c.createLinearGradient(0, 0, 0, H);
          bg.addColorStop(0, '#0f0c10');
          bg.addColorStop(0.58, '#261418');
          bg.addColorStop(1, '#090b0f');
          c.fillStyle = bg;
          c.fillRect(0, 0, W, H);
        }
      }

      // Striped retro sunset disc
      const sunR = Math.min(W, H) * 0.24;
      const sunX = W / 2;
      const sunY = horizonY - sunR * 0.18;
      drawGlow(c, sunX, sunY, sunR * 2.1, params.sunBottom, 0.38, !transparent);

      const disc = scratch('sw_sun', W, H);
      const dg = disc.getContext('2d');
      const sg = dg.createLinearGradient(0, sunY - sunR, 0, sunY + sunR);
      sg.addColorStop(0, params.sunTop);
      sg.addColorStop(0.55, '#ff8533');
      sg.addColorStop(1, params.sunBottom);
      dg.fillStyle = sg;
      dg.beginPath();
      dg.arc(sunX, sunY, sunR, 0, Math.PI * 2);
      dg.fill();
      // Cut out retro horizontal blinds stripes across lower half of sun
      dg.globalCompositeOperation = 'destination-out';
      for (let i = 0; i < 7; i++) {
        const sy = sunY + i * (sunR * 0.15) + 4 * u;
        const sh = (4 + i * 3.8) * u;
        dg.fillRect(sunX - sunR - 10, sy, sunR * 2 + 20, sh);
      }
      // Clip bottom at horizon
      dg.fillRect(0, horizonY, W, H - horizonY);
      c.drawImage(disc, 0, 0);

      // Perspective rolling neon grid below horizon
      c.save();
      c.beginPath();
      c.rect(0, horizonY, W, H - horizonY);
      c.clip();
      c.strokeStyle = rgba(params.gridColor, 0.78);
      c.lineWidth = 2.6 * u;
      c.shadowColor = params.gridColor;
      c.shadowBlur = 12 * u;

      // Vertical receding spokes
      for (let i = -9; i <= 9; i++) {
        c.beginPath();
        c.moveTo(W / 2 + i * 70 * u, horizonY);
        c.lineTo(W / 2 + i * 310 * u, H + 40 * u);
        c.stroke();
      }
      // Scrolling horizontal perspective bars
      const phase = (t * params.speed * 0.65) % 1;
      for (let i = 0; i < 12; i++) {
        const k = (i + phase) / 12;
        const y = horizonY + Math.pow(k, 2.2) * (H - horizonY);
        c.globalAlpha = clamp(k * 1.4, 0.15, 0.92);
        c.beginPath();
        c.moveTo(0, y);
        c.lineTo(W, y);
        c.stroke();
      }
      c.restore();

      // Horizon laser line glow
      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'lighter';
      const hg = c.createLinearGradient(0, horizonY - 22 * u, 0, horizonY + 22 * u);
      hg.addColorStop(0, rgba(params.gridColor, 0));
      hg.addColorStop(0.5, rgba('#fff4d9', 0.85));
      hg.addColorStop(1, rgba(params.gridColor, 0));
      c.fillStyle = hg;
      c.fillRect(0, horizonY - 22 * u, W, 44 * u);
      c.restore();
    },
  },

  // 14. 磨砂玻璃流动极光光带
  {
    id: 'light.aurora-glass',
    track: 'code',
    category: 'lighting',
    name: '磨砂玻璃流动极光光带',
    nameEn: 'Aurora Diffused Glass Bands',
    description: '柔和青绿与琥珀极光带在磨砂玻璃后缓缓起伏流淌，清透高级的品牌氛围底光',
    tags: ['灯光', '极光', '弥散', '磨砂玻璃', '品牌', '透明叠层'],
    source: { type: 'adapted', origin: 'mg-styles-15 (MIT)', ref: 'demos/12-aurora-glass' },
    defaultDuration: 4.5,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'colorA', label: '主极光色', type: 'color', default: '#2ec4b6' },
      { key: 'colorB', label: '暖辅光色', type: 'color', default: '#e5a93c' },
      { key: 'colorC', label: '点缀高光', type: 'color', default: '#9be7d8' },
      { key: 'intensity', label: '极光浓度', type: 'number', default: 0.72, min: 0.2, max: 1.2, step: 0.05 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      maybeDrawBase(c, W, H, sceneA, transparent);
      const R = Math.max(W, H) * 0.52;

      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'screen';
      const x1 = W * (0.28 + 0.16 * Math.sin(t * 0.65));
      const y1 = H * (0.36 + 0.12 * Math.cos(t * 0.5));
      const x2 = W * (0.72 + 0.14 * Math.cos(t * 0.55 + 1.1));
      const y2 = H * (0.58 + 0.14 * Math.sin(t * 0.7));
      const x3 = W * (0.5 + 0.22 * Math.sin(t * 0.42 + 2.3));
      const y3 = H * (0.28 + 0.18 * Math.sin(t * 0.62));

      drawGlow(c, x1, y1, R * 0.95, params.colorA, 0.48 * params.intensity, !transparent);
      drawGlow(c, x2, y2, R * 0.88, params.colorB, 0.42 * params.intensity, !transparent);
      drawGlow(c, x3, y3, R * 0.72, params.colorC, 0.32 * params.intensity, !transparent);

      // Subtle frosted diagonal glass light plane
      const glass = c.createLinearGradient(0, 0, W, H);
      glass.addColorStop(0, rgba('#ffffff', 0.12 * params.intensity));
      glass.addColorStop(0.5, 'rgba(255,255,255,0)');
      glass.addColorStop(1, rgba('#ffffff', 0.06 * params.intensity));
      c.fillStyle = glass;
      c.fillRect(0, 0, W, H);
      c.restore();
    },
  },

  // 15. 霓虹玻璃灯管与湿地面反光
  {
    id: 'light.neon-tube-glow',
    track: 'code',
    category: 'lighting',
    name: '霓虹灯管与湿地面反光',
    nameEn: 'Glass Neon Tube & Wet Reflection',
    description: '带玻璃管芯、电极黑帽与气体光晕的真实灯管，并在画面底部湿沥青拉出波纹倒影',
    tags: ['灯光', '霓虹', '灯管', '雨夜', '反光', '透明叠层'],
    source: { type: 'inspired', origin: 'lemo-opuscar (MIT 代码概念启发 · 独立重写)', ref: 'styles/neon-tubes/demo/film.js' },
    defaultDuration: 3.6,
    supportsAlpha: true,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'tubeColor', label: '主灯管色', type: 'color', default: '#ff5d42' },
      { key: 'altColor', label: '副灯管色', type: 'color', default: '#3df5ff' },
      { key: 'intensity', label: '辉光强度', type: 'number', default: 1.0, min: 0.4, max: 1.5, step: 0.05 },
      { key: 'rain', label: '雨丝反光', type: 'boolean', default: true },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, transparent, params }) {
      maybeDrawBase(c, W, H, sceneA, transparent);
      const u = Math.min(W, H) / 1080;
      const flick = 0.92 + 0.08 * Math.sin(t * 7.5) * (hash(Math.floor(t * 18), 5) > 0.12 ? 1 : 0.65);

      const drawTube = (x1, y1, x2, y2, col) => {
        c.save();
        c.lineCap = 'round';
        // Outer gas bloom
        c.globalCompositeOperation = transparent ? 'source-over' : 'lighter';
        c.strokeStyle = rgba(col, 0.24 * params.intensity * flick);
        c.lineWidth = 44 * u;
        c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke();
        c.strokeStyle = rgba(col, 0.72 * params.intensity * flick);
        c.lineWidth = 15 * u;
        c.stroke();
        // Hot bore core
        c.strokeStyle = rgba('#fff8f2', 0.96 * flick);
        c.lineWidth = 5 * u;
        c.stroke();
        // Blacked-out electrode caps at both ends
        c.globalCompositeOperation = 'source-over';
        c.fillStyle = '#14161b';
        c.beginPath(); c.arc(x1, y1, 8 * u, 0, Math.PI * 2); c.fill();
        c.beginPath(); c.arc(x2, y2, 8 * u, 0, Math.PI * 2); c.fill();
        c.restore();
      };

      drawTube(W * 0.16, H * 0.22, W * 0.44, H * 0.22, params.tubeColor);
      drawTube(W * 0.56, H * 0.34, W * 0.84, H * 0.34, params.altColor);

      // Wet street puddle ripple reflections along bottom band
      const wetY = H * 0.74;
      c.save();
      c.globalCompositeOperation = transparent ? 'source-over' : 'screen';
      const r = rng(771);
      for (let i = 0; i < 18; i++) {
        const k = i / 18;
        const y = wetY + k * (H - wetY) * 0.96;
        const wave = Math.sin(t * 4.5 + i * 1.4) * 18 * u;
        const w1 = (110 + k * 210 + r() * 80) * u;
        const a = (0.14 + 0.14 * (1 - k)) * params.intensity * flick;
        c.fillStyle = rgba(params.tubeColor, a);
        c.fillRect(W * 0.3 - w1 / 2 + wave, y, w1, (5 + k * 7) * u);
        c.fillStyle = rgba(params.altColor, a);
        c.fillRect(W * 0.7 - w1 / 2 - wave, y + 3 * u, w1, (5 + k * 7) * u);
      }

      if (params.rain) {
        c.strokeStyle = rgba('#d4efff', 0.26);
        c.lineWidth = 1.6 * u;
        const rr = rng(888);
        for (let i = 0; i < 56; i++) {
          const rx = ((rr() * W + t * 180) % W);
          const ry = ((rr() * H + t * 920) % H);
          const len = (24 + rr() * 44) * u;
          c.beginPath();
          c.moveTo(rx, ry);
          c.lineTo(rx + len * 0.18, ry + len);
          c.stroke();
        }
      }
      c.restore();
    },
  },
];
