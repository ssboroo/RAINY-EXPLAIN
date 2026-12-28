/**
 * erDuo-MotionCraft (MotionCraft Templates) — Camera Movements (12 executable templates, prefix: cam.*) + CameraTrack helper.
 * Copyright (c) 2026 耳朵Kerber — MIT License.
 * Camera math adapted in concept from huashu-art-motion (MIT), mg-styles-15 (MIT), and lemo-opuscar (MIT code ideas only).
 * See THIRD_PARTY_NOTICES.md and LICENSES/.
 */

import { clamp, lerp, seg, ss, rgba } from '../core/math.js';
import { sineInOut, cubicInOut, expoInOut, longTail, slamK, PULSE } from '../core/easing.js';
import { resolveStage, fontSpec } from '../core/stage.js';
import { scratch, roundRectPath } from '../core/canvas.js';

/** Reusable CameraTrack solver for world-canvas explainers. */
export const CameraTrack = {
  zlerp: (z0, z1, e) => z0 * Math.pow(z1 / Math.max(0.001, z0), e),
  apply(c, cam, W, H) {
    const x = cam.x ?? W / 2;
    const y = cam.y ?? H / 2;
    const z = cam.z ?? 1;
    const r = cam.r || 0;
    c.translate(W / 2, H / 2);
    if (r) c.rotate(r);
    c.scale(z, z);
    c.translate(-x, -y);
  },
  drift(t, amp = 10, seed = 0) {
    return [
      amp * Math.sin(t * 0.9 + seed) + amp * 0.4 * Math.sin(t * 2.3 + seed * 2),
      amp * 0.7 * Math.sin(t * 1.1 + seed * 3),
    ];
  },
  solve(base, events, t) {
    let cam = { x: base.x, y: base.y, z: base.z ?? 1, r: base.r ?? 0 };
    let zMul = 1;
    let dy = 0;
    let moving = false;
    const sorted = [...events].sort((a, b) => a.at - b.at);
    for (const e of sorted) {
      if (t < e.at) break;
      const kind = e.kind || 'push';
      if (kind === 'cut') {
        cam = { x: e.x ?? cam.x, y: e.y ?? cam.y, z: e.z ?? cam.z, r: e.r ?? cam.r };
        continue;
      }
      if (kind === 'slam') {
        const d = e.dur || PULSE.slam;
        const k = (t - e.at) / d;
        if (k < 1) {
          zMul *= slamK(k, e.from ?? 1.5, e.under ?? 0.93);
          moving = true;
        }
        continue;
      }
      if (kind === 'shake') {
        const d = e.dur || 0.22;
        const k = (t - e.at) / d;
        if (k < 1) {
          dy += (e.amp ?? 16) * Math.sin(k * Math.PI * 5) * (1 - k) / Math.max(0.2, cam.z);
          moving = true;
        }
        continue;
      }
      const defD = { pan: PULSE.pan, punch: PULSE.punch, glide: PULSE.glide, pull: PULSE.pull, push: PULSE.push }[kind] ?? PULSE.push;
      const defE = kind === 'punch' || kind === 'pan' ? cubicInOut : kind === 'pull' ? longTail : sineInOut;
      const d = e.dur || defD;
      const p = (e.ease || defE)(clamp((t - e.at) / d));
      if (p < 1) moving = true;
      const tx = e.x ?? cam.x;
      const ty = e.y ?? cam.y;
      const tz = e.z ?? (kind === 'pull' ? cam.z * (1 + (e.k ?? -0.2)) : cam.z * (1 + (e.k ?? (kind === 'punch' ? 0.28 : 0.2))));
      const tr = e.r ?? cam.r;
      cam = {
        x: lerp(cam.x, tx, p),
        y: lerp(cam.y, ty, p),
        z: CameraTrack.zlerp(cam.z, Math.max(0.5, tz), p),
        r: lerp(cam.r, tr, p),
      };
    }
    return { x: cam.x, y: cam.y + dy, z: cam.z * zMul, r: cam.r, moving };
  },
};

function drawCameraHud(c, W, H, cam, t, label) {
  const st = resolveStage(undefined, W, H);
  const u = st.u;
  const pad = 42 * u;
  const corner = 30 * u;

  c.save();
  c.strokeStyle = 'rgba(229,169,60,0.72)';
  c.lineWidth = 3 * u;
  const drawC = (sx, sy) => {
    const x = sx < 0 ? pad : W - pad;
    const y = sy < 0 ? pad : H - pad;
    c.beginPath();
    c.moveTo(x - sx * corner, y);
    c.lineTo(x, y);
    c.lineTo(x, y - sy * corner);
    c.stroke();
  };
  drawC(-1, -1); drawC(1, -1); drawC(-1, 1); drawC(1, 1);

  // Subtle center crosshair
  c.strokeStyle = 'rgba(255,255,255,0.42)';
  c.lineWidth = 1.8 * u;
  c.beginPath();
  c.moveTo(st.cx - 16 * u, st.cy); c.lineTo(st.cx + 16 * u, st.cy);
  c.moveTo(st.cx, st.cy - 16 * u); c.lineTo(st.cx, st.cy + 16 * u);
  c.stroke();

  // Top telemetry badge
  const focalMm = Math.round(35 * cam.z);
  const badge = `${label} · ${cam.z.toFixed(2)}× (${focalMm}mm) · ${cam.moving ? 'MOVING' : 'HOLD'}`;
  c.font = fontSpec('mono', 20 * u, '700');
  const bw = c.measureText(badge).width + 32 * u;
  c.fillStyle = 'rgba(10,12,16,0.72)';
  roundRectPath(c, pad + 18 * u, pad + 16 * u, bw, 40 * u, 8 * u);
  c.fill();
  c.fillStyle = cam.moving ? '#e5a93c' : '#9ee5b4';
  c.textAlign = 'left';
  c.textBaseline = 'middle';
  c.fillText(badge, pad + 34 * u, pad + 36 * u);

  // Bottom coords
  c.font = fontSpec('mono', 18 * u, '600');
  c.fillStyle = 'rgba(245,241,232,0.78)';
  c.textAlign = 'right';
  c.fillText(`X:${Math.round(cam.x)}  Y:${Math.round(cam.y)}  ROT:${((cam.r * 180) / Math.PI).toFixed(1)}°  T:${t.toFixed(2)}s`, W - pad - 18 * u, H - pad - 24 * u);
  c.restore();
}

function drawTransformedScene(c, W, H, scene, cam, overscan = 1.0) {
  c.save();
  c.fillStyle = '#0a0b0e';
  c.fillRect(0, 0, W, H);
  CameraTrack.apply(c, { x: cam.x, y: cam.y, z: cam.z * overscan, r: cam.r }, W, H);
  c.drawImage(scene, 0, 0, W, H);
  c.restore();
}

export const CAMERA_TEMPLATES = [
  // 1. 叙事缓推
  {
    id: 'cam.slow-push',
    track: 'code',
    category: 'camera',
    name: '叙事缓推',
    nameEn: 'Slow Narrative Push-In',
    description: '对数缩放 sineInOut 缓推至细节主体，适合科普讲解与情绪渐进过渡',
    tags: ['运镜', '缓推', '过渡', '对数缩放'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/camera.js (CAM.track push)' },
    defaultDuration: 2.6,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'zoom', label: '推近倍率', type: 'number', default: 1.32, min: 1.08, max: 1.8, step: 0.04 },
      { key: 'focusX', label: '焦点 X', type: 'number', default: 0.56, min: 0.25, max: 0.75, step: 0.02 },
      { key: 'focusY', label: '焦点 Y', type: 'number', default: 0.44, min: 0.25, max: 0.75, step: 0.02 },
    ],
    render({ ctx: c, width: W, height: H, t, duration, sceneA, showHud, params }) {
      const fx = W * params.focusX;
      const fy = H * params.focusY;
      const cam = CameraTrack.solve(
        { x: W / 2, y: H / 2, z: 1 },
        [{ at: 0.25, kind: 'push', x: fx, y: fy, z: params.zoom, dur: Math.max(0.8, duration - 0.5) }],
        t,
      );
      drawTransformedScene(c, W, H, sceneA, cam);
      if (showHud) drawCameraHud(c, W, H, cam, t, 'SLOW PUSH');
    },
  },

  // 2. 重音快推
  {
    id: 'cam.punch-zoom',
    track: 'code',
    category: 'camera',
    name: '重音快推',
    nameEn: 'Punch Zoom Accent',
    description: '停住 → 0.28s 爆发快推 → 钉住不动，专留给揭晓、反转、关键数字落地那一拍',
    tags: ['运镜', '快推', '重音', '揭晓'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/camera.js (CAM.track punch)' },
    defaultDuration: 2.0,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'zoom', label: '冲击倍率', type: 'number', default: 1.34, min: 1.15, max: 1.7, step: 0.02 },
      { key: 'hitAt', label: '触发时刻(秒)', type: 'number', default: 0.45, min: 0.1, max: 1.2, step: 0.05 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, showHud, params }) {
      const cam = CameraTrack.solve(
        { x: W / 2, y: H / 2, z: 1 },
        [{ at: params.hitAt, kind: 'punch', z: params.zoom, dur: PULSE.punch }],
        t,
      );
      drawTransformedScene(c, W, H, sceneA, cam);
      if (showHud) drawCameraHud(c, W, H, cam, t, 'PUNCH ZOOM');
    },
  },

  // 3. 长尾拉远揭示
  {
    id: 'cam.pull-reveal',
    track: 'code',
    category: 'camera',
    name: '长尾拉远揭示',
    nameEn: 'Long-Tail Pull-Out Reveal',
    description: '自特写起步快速拉远、长尾缓停揭示全景，适合章节收束与宏大环境交代',
    tags: ['运镜', '拉远', '揭示', '收束'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/camera.js (CAM.track pull)' },
    defaultDuration: 2.8,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'startZoom', label: '起始近景倍率', type: 'number', default: 1.95, min: 1.3, max: 2.8, step: 0.05 },
    ],
    render({ ctx: c, width: W, height: H, t, duration, sceneA, showHud, params }) {
      const cam = CameraTrack.solve(
        { x: W * 0.56, y: H * 0.42, z: params.startZoom },
        [{ at: 0.18, kind: 'pull', x: W / 2, y: H / 2, z: 1.0, dur: Math.max(1.0, duration * 0.68) }],
        t,
      );
      drawTransformedScene(c, W, H, sceneA, cam);
      if (showHud) drawCameraHud(c, W, H, cam, t, 'PULL REVEAL');
    },
  },

  // 4. 调查桌多焦点横移
  {
    id: 'cam.desk-glide',
    track: 'code',
    category: 'camera',
    name: '调查桌多焦点横移',
    nameEn: 'Multi-Focus Desk Glide',
    description: '在同一画布上平滑从左焦点移至右焦点再回到全景，Vox 调查桌核心运镜语法',
    tags: ['运镜', '横移', 'Vox', '多焦点'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/camera.js (CAM.track glide)' },
    defaultDuration: 3.4,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'zoom', label: '浏览倍率', type: 'number', default: 1.48, min: 1.2, max: 1.85, step: 0.05 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, showHud, params }) {
      const cam = CameraTrack.solve(
        { x: W * 0.34, y: H * 0.46, z: params.zoom },
        [
          { at: 0.55, kind: 'glide', x: W * 0.66, y: H * 0.5, z: params.zoom, dur: 0.95 },
          { at: 2.0, kind: 'pull', x: W / 2, y: H / 2, z: 1.0, dur: 1.0 },
        ],
        t,
      );
      drawTransformedScene(c, W, H, sceneA, cam);
      if (showHud) drawCameraHud(c, W, H, cam, t, 'DESK GLIDE');
    },
  },

  // 5. 高速甩镜带动态模糊
  {
    id: 'cam.whip-pan-blur',
    track: 'code',
    category: 'camera',
    name: '高速甩镜带动态模糊',
    nameEn: 'Whip Pan with Motion Blur',
    description: '高加速度横向甩镜配合真实多帧速度方向叠影模糊，视线骤转极富冲击',
    tags: ['运镜', '甩镜', '动态模糊', '喜剧节奏'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/camera.js (CAM.motionBlur)' },
    defaultDuration: 2.2,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'zoom', label: '基础倍率', type: 'number', default: 1.38, min: 1.2, max: 1.7, step: 0.04 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, showHud, params }) {
      const solve = (tt) =>
        CameraTrack.solve(
          { x: W * 0.36, y: H * 0.5, z: params.zoom },
          [
            { at: 0.42, kind: 'pan', x: W * 0.64, y: H * 0.48, dur: 0.28, ease: expoInOut },
            { at: 1.3, kind: 'pan', x: W * 0.4, y: H * 0.52, dur: 0.28, ease: expoInOut },
          ],
          tt,
        );
      const cam = solve(t);
      const prev = solve(Math.max(0, t - 1 / 60));
      const vx = (cam.x - prev.x) * cam.z;
      const vy = (cam.y - prev.y) * cam.z;
      const sp = Math.hypot(vx, vy);

      if (sp > 2) {
        const tmp = scratch('cam_whip', W, H);
        drawTransformedScene(tmp.getContext('2d'), W, H, sceneA, cam);
        c.fillStyle = '#090a0d';
        c.fillRect(0, 0, W, H);
        for (let i = 0; i < 7; i++) {
          const q = i / 6 - 0.5;
          c.save();
          c.globalAlpha = i === 0 ? 1 : 0.28;
          c.drawImage(tmp, -vx * q * 1.4, -vy * q * 1.4);
          c.restore();
        }
      } else {
        drawTransformedScene(c, W, H, sceneA, cam);
      }
      if (showHud) drawCameraHud(c, W, H, cam, t, 'WHIP PAN');
    },
  },

  // 6. 砸入冲击震镜
  {
    id: 'cam.slam-shake',
    track: 'code',
    category: 'camera',
    name: '砸入冲击震镜',
    nameEn: 'Impact Slam & Shake',
    description: '整帧高空砸落过冲回弹 + 4 帧垂直阻尼震镜，适合重磅结论与盖章同步触发',
    tags: ['运镜', '砸入', '震镜', '重音', '冲击'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/camera.js (slam / shake)' },
    defaultDuration: 1.8,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'amp', label: '震镜幅度', type: 'number', default: 26, min: 8, max: 52, step: 2 },
      { key: 'slamFrom', label: '起始放大倍率', type: 'number', default: 1.55, min: 1.2, max: 1.9, step: 0.05 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, showHud, params }) {
      const cam = CameraTrack.solve(
        { x: W / 2, y: H / 2, z: 1.0 },
        [
          { at: 0.2, kind: 'slam', from: params.slamFrom, dur: 0.22 },
          { at: 0.32, kind: 'shake', amp: params.amp * (Math.min(W, H) / 1080), dur: 0.24 },
        ],
        t,
      );
      drawTransformedScene(c, W, H, sceneA, cam, 1.06);
      if (showHud) drawCameraHud(c, W, H, cam, t, 'SLAM + SHAKE');
    },
  },

  // 7. 三层景深视差深推
  {
    id: 'cam.parallax-depth',
    track: 'code',
    category: 'camera',
    name: '三层景深视差深推',
    nameEn: '3-Layer Parallax Depth Push',
    description: '远景/中景/前景按不同深度系数 d 缩放位移（z^d），呈现电影轨道立体穿梭感',
    tags: ['运镜', '视差', '景深', '3D感', '立体'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/camera.js (CAM.layer)' },
    defaultDuration: 3.2,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'depth', label: '视差强度', type: 'number', default: 1.0, min: 0.4, max: 1.8, step: 0.1 },
    ],
    render({ ctx: c, width: W, height: H, t, duration, showHud, params }) {
      const st = resolveStage(undefined, W, H);
      const u = st.u;
      const p = sineInOut(seg(t, 0, duration));
      const cam = {
        x: W / 2 + Math.sin(p * Math.PI) * 140 * u * params.depth,
        y: H / 2 - Math.sin(p * Math.PI) * 30 * u,
        z: CameraTrack.zlerp(1.0, 1.48, p),
        r: 0,
        moving: p > 0 && p < 1,
      };

      const applyLayer = (d, fn) => {
        c.save();
        CameraTrack.apply(
          c,
          { x: lerp(W / 2, cam.x, d), y: lerp(H / 2, cam.y, d), z: Math.pow(cam.z, d) },
          W,
          H,
        );
        fn();
        c.restore();
      };

      // Far sky & sun (d = 0.25)
      const sky = c.createLinearGradient(0, 0, 0, H);
      sky.addColorStop(0, '#10141c');
      sky.addColorStop(0.58, '#26211f');
      sky.addColorStop(1, '#12100f');
      c.fillStyle = sky;
      c.fillRect(0, 0, W, H);

      applyLayer(0.22, () => {
        const sun = c.createRadialGradient(W * 0.52, H * 0.42, 0, W * 0.52, H * 0.42, 340 * u);
        sun.addColorStop(0, 'rgba(255,222,155,0.92)');
        sun.addColorStop(0.35, 'rgba(229,150,74,0.42)');
        sun.addColorStop(1, 'rgba(229,150,74,0)');
        c.fillStyle = sun;
        c.fillRect(-W * 0.4, -H * 0.2, W * 1.8, H * 1.4);
        // Far ridge silhouette extended beyond frame to avoid edge gaps during lateral drift
        c.fillStyle = '#1b1d24';
        c.beginPath();
        c.moveTo(-W * 0.5, H * 1.3);
        c.lineTo(W * 0.15, H * 0.56);
        c.lineTo(W * 0.42, H * 0.48);
        c.lineTo(W * 0.72, H * 0.58);
        c.lineTo(W * 1.45, H * 0.46);
        c.lineTo(W * 1.5, H * 1.3);
        c.closePath();
        c.fill();
      });

      // Midground architectural monoliths (d = 0.65)
      applyLayer(0.65, () => {
        c.fillStyle = '#262220';
        c.fillRect(W * 0.12, H * 0.34, 150 * u, H * 0.9);
        c.fillRect(W * 0.74, H * 0.3, 180 * u, H * 0.95);
        c.fillStyle = 'rgba(245,204,122,0.52)';
        c.fillRect(W * 0.12 + 28 * u, H * 0.4, 24 * u, 280 * u);
        c.fillRect(W * 0.74 + 128 * u, H * 0.36, 20 * u, 320 * u);
      });

      // Foreground frame pillars (d = 1.25) extended wide to prevent side gaps
      applyLayer(1.25, () => {
        c.fillStyle = '#0d0f13';
        c.fillRect(-380 * u, -240 * u, 480 * u, H + 480 * u);
        c.fillRect(W - 100 * u, -240 * u, 480 * u, H + 480 * u);
        // Illuminated floor guide grid
        c.strokeStyle = 'rgba(229,169,60,0.28)';
        c.lineWidth = 2 * u;
        for (let i = -3; i <= 3; i++) {
          c.beginPath();
          c.moveTo(W / 2 + i * 110 * u, H * 0.66);
          c.lineTo(W / 2 + i * 320 * u, H * 1.15);
          c.stroke();
        }
      });

      if (showHud) drawCameraHud(c, W, H, cam, t, 'PARALLAX 3L');
    },
  },

  // 8. 手持呼吸微漂
  {
    id: 'cam.handheld-drift',
    track: 'code',
    category: 'camera',
    name: '手持呼吸微漂',
    nameEn: 'Organic Handheld Breathing',
    description: '双频非同步正弦叠加微漂 + 极轻旋转，给纯氛围镜头与艺术静帧注入纪实手持生命力',
    tags: ['运镜', '手持', '微漂', '呼吸感', '氛围'],
    source: { type: 'adapted', origin: 'huashu-art-motion (MIT)', ref: 'lib/camera.js (CAM.drift)' },
    defaultDuration: 4.0,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'amp', label: '抖动幅度', type: 'number', default: 18, min: 4, max: 38, step: 2 },
      { key: 'overscan', label: '防黑边余量', type: 'number', default: 1.09, min: 1.04, max: 1.2, step: 0.01 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, showHud, params }) {
      const [dx, dy] = CameraTrack.drift(t, params.amp * (Math.min(W, H) / 1080), 2.1);
      const rot = Math.sin(t * 0.72) * 0.011;
      const cam = { x: W / 2 + dx, y: H / 2 + dy, z: 1, r: rot, moving: true };
      drawTransformedScene(c, W, H, sceneA, cam, params.overscan);
      if (showHud) drawCameraHud(c, W, H, cam, t, 'HANDHELD');
    },
  },

  // 9. 荷兰角倾斜压迫推进
  {
    id: 'cam.dutch-tilt-push',
    track: 'code',
    category: 'camera',
    name: '荷兰角倾斜压迫推进',
    nameEn: 'Dutch Tilt Tension Push',
    description: '镜头缓慢倾斜并压迫推近，快速制造不安、悬疑、失衡与戏剧张力',
    tags: ['运镜', '荷兰角', '倾斜', '悬疑', '张力'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 2.8,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'tiltDeg', label: '倾斜角度', type: 'number', default: -9, min: -16, max: 16, step: 1 },
      { key: 'zoom', label: '推进倍率', type: 'number', default: 1.38, min: 1.18, max: 1.75, step: 0.04 },
    ],
    render({ ctx: c, width: W, height: H, t, duration, sceneA, showHud, params }) {
      const p = sineInOut(seg(t, 0, duration));
      const cam = {
        x: W / 2,
        y: H / 2,
        z: CameraTrack.zlerp(1.16, params.zoom, p),
        r: ((params.tiltDeg * Math.PI) / 180) * p,
        moving: p > 0 && p < 1,
      };
      drawTransformedScene(c, W, H, sceneA, cam, 1.04);
      if (showHud) drawCameraHud(c, W, H, cam, t, 'DUTCH TILT');
    },
  },

  // 10. BPM 节拍卡点律动缩放
  {
    id: 'cam.beat-bounce-zoom',
    track: 'code',
    category: 'camera',
    name: 'BPM 节拍卡点律动缩放',
    nameEn: 'BPM Beat Bounce Zoom',
    description: '严格按 BPM 拍号触发指数衰减律动缩放，混剪、音乐 MV 与高燃预告卡点专用',
    tags: ['运镜', '卡点', 'BPM', '音乐', '律动'],
    source: { type: 'original', origin: 'MotionCraft 原创' },
    defaultDuration: 3.0,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'bpm', label: '节拍 BPM', type: 'number', default: 120, min: 70, max: 180, step: 2 },
      { key: 'kick', label: '卡点冲击量', type: 'number', default: 0.14, min: 0.04, max: 0.28, step: 0.02 },
    ],
    render({ ctx: c, width: W, height: H, t, sceneA, showHud, params }) {
      const period = 60 / Math.max(40, params.bpm);
      const phase = (t % period) / period;
      const bounce = Math.exp(-phase * 7.5);
      const z = 1.02 + params.kick * bounce;
      const cam = { x: W / 2, y: H / 2, z, r: 0, moving: bounce > 0.05 };
      drawTransformedScene(c, W, H, sceneA, cam);
      if (showHud) drawCameraHud(c, W, H, cam, t, `BPM ${params.bpm}`);
    },
  },

  // 11. 移轴微缩景观镜头
  {
    id: 'cam.tilt-shift-mini',
    track: 'code',
    category: 'camera',
    name: '移轴微缩景观镜头',
    nameEn: 'Tilt-Shift Miniature Lens',
    description: '上下边缘浅景深虚化带 + 中部锐利焦点提升饱和度 + 极缓横推，呈现玩具模型世界质感',
    tags: ['运镜', '移轴', '微缩', '景深', '模型感'],
    source: { type: 'inspired', origin: 'lemo-opuscar (MIT 代码概念启发 · 独立重写)', ref: 'styles/tilt-shift/demo/post.js' },
    defaultDuration: 3.4,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'focusY', label: '焦平面位置', type: 'number', default: 0.54, min: 0.25, max: 0.78, step: 0.02 },
      { key: 'bandHeight', label: '清晰带高度', type: 'number', default: 0.24, min: 0.12, max: 0.42, step: 0.02 },
      { key: 'blurPx', label: '散景模糊 px', type: 'number', default: 14, min: 4, max: 24, step: 2 },
      { key: 'saturation', label: '色彩饱和度', type: 'number', default: 1.28, min: 1.0, max: 1.6, step: 0.04 },
    ],
    render({ ctx: c, width: W, height: H, t, duration, sceneA, showHud, params }) {
      const p = sineInOut(seg(t, 0, duration));
      const cam = {
        x: lerp(W * 0.47, W * 0.53, p),
        y: H * 0.5,
        z: CameraTrack.zlerp(1.06, 1.18, p),
        r: 0,
        moving: p > 0 && p < 1,
      };

      const sharp = scratch('ts_sharp', W, H);
      const sg = sharp.getContext('2d');
      sg.filter = `saturate(${params.saturation}) contrast(1.06)`;
      drawTransformedScene(sg, W, H, sceneA, cam);
      sg.filter = 'none';

      // Full blurred base layer
      c.save();
      c.filter = `blur(${params.blurPx}px) saturate(${params.saturation})`;
      c.drawImage(sharp, 0, 0);
      c.restore();

      // Feather-masked crisp miniature focal band
      const fy = H * params.focusY;
      const half = (H * params.bandHeight) / 2;
      const feather = H * 0.12;
      const band = scratch('ts_band', W, H);
      const bg = band.getContext('2d');
      bg.drawImage(sharp, 0, 0);
      bg.globalCompositeOperation = 'destination-in';
      const mg = bg.createLinearGradient(0, Math.max(0, fy - half - feather), 0, Math.min(H, fy + half + feather));
      mg.addColorStop(0, 'rgba(0,0,0,0)');
      mg.addColorStop(0.28, 'rgba(0,0,0,1)');
      mg.addColorStop(0.72, 'rgba(0,0,0,1)');
      mg.addColorStop(1, 'rgba(0,0,0,0)');
      bg.fillStyle = mg;
      bg.fillRect(0, 0, W, H);

      c.drawImage(band, 0, 0);
      if (showHud) drawCameraHud(c, W, H, cam, t, 'TILT-SHIFT');
    },
  },

  // 12. Ken Burns 慢推卡点快冲
  {
    id: 'cam.kenburns-punch',
    track: 'code',
    category: 'camera',
    name: 'Ken Burns 慢推卡点快冲',
    nameEn: 'Ken Burns + Beat Punch-In',
    description: '纪实照片慢推 + 极轻呼吸手持晃动 + 关键拍骤然快冲放大，Vlog 与花字底镜黄金搭档',
    tags: ['运镜', 'KenBurns', '快推', '手持', 'Vlog', '综艺'],
    source: { type: 'adapted', origin: 'mg-styles-15 (MIT)', ref: 'prompts/18-hanazi.md' },
    defaultDuration: 3.2,
    supportsAlpha: false,
    recommendedAspects: ['16:9', '9:16', '1:1'],
    params: [
      { key: 'punchAt', label: '卡点快冲(秒)', type: 'number', default: 1.4, min: 0.4, max: 2.4, step: 0.1 },
      { key: 'shakeAmp', label: '手持微晃量', type: 'number', default: 10, min: 0, max: 24, step: 2 },
      { key: 'punchZoom', label: '快冲倍率', type: 'number', default: 1.36, min: 1.15, max: 1.7, step: 0.04 },
    ],
    render({ ctx: c, width: W, height: H, t, duration, sceneA, showHud, params }) {
      const [dx, dy] = CameraTrack.drift(t, params.shakeAmp * (Math.min(W, H) / 1080), 4.7);
      const baseZ = lerp(1.04, 1.16, seg(t, 0, duration));
      const cam = CameraTrack.solve(
        { x: W / 2, y: H / 2, z: baseZ },
        [
          { at: params.punchAt, kind: 'punch', z: params.punchZoom, dur: 0.22 },
          { at: params.punchAt + 0.05, kind: 'shake', amp: params.shakeAmp * 1.1, dur: 0.2 },
        ],
        t,
      );
      cam.x += dx;
      cam.y += dy;
      drawTransformedScene(c, W, H, sceneA, cam, 1.03);
      if (showHud) drawCameraHud(c, W, H, cam, t, 'KB + PUNCH');
    },
  },
];
